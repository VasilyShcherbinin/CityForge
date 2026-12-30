"""Albert Road South. Retain v2 EA roof heights and all footprint positions."""

import json

import trimesh
from frontages import rectangles
from marina_north import (
    BLUE,
    CREAM,
    EVIDENCE,
    GLASS,
    IRON,
    RED,
    SOURCE,
    WHITE,
    align,
    panel,
    portal,
    royal,
    shutter,
)
from union_castle import Geometry


def mansion(m, w, z, h):
    # The historic street photo shows a cream base, keystones over twelve
    # upper sashes, a narrow blue end door and a pediment at the eighth bay.
    # The released EA block is substantially taller. Repeat the top motif.
    step = h / 8
    panel(m, w / 2, z, w, h, 0.182, RED, "brick")
    panel(m, w / 2, z, w, step, 0.196, (226, 219, 205), "plain")
    m.box(w / 2, -0.159, z + h - 0.17, w, 0.37, 0.15, IRON, "stone")
    m.box(w / 2, -0.156, z + step - 0.11, w, 0.35, 0.115, WHITE, "stone")
    bay = w / 12
    for j in range(12):
        x = bay * (j + 0.5)
        for k in range(8):
            t = z + step * k
            if k == 0 and j in (0, 7):
                portal(m, x, t, 1.22, 2.27, 0.245, BLUE if j == 0 else WHITE)
                if j == 7:
                    for s in [-1, 1]:
                        m.box(
                            x + s * 0.84, -0.424, t, 0.143, 0.145, 2.43, WHITE, "stone"
                        )
                    m.poly(
                        [
                            (x - 1.06, -0.56, t + 2.43),
                            (x + 1.06, -0.56, t + 2.43),
                            (x, -0.56, t + 2.89),
                        ],
                        CREAM,
                        "stone",
                    )
                    m.box(x, -0.38, t + 2.38, 2.08, 0.77, 0.108, WHITE, "stone")
                continue
            panel(m, x, t + 0.58, 1.09, 1.79, 0.216, WHITE)
            panel(m, x, t + 0.642, 0.973, 1.66, 0.23, GLASS, "glass")
            panel(m, x, t + 1.47, 1.01, 0.059, 0.248, WHITE)
            for dx in [-0.163, 0.163]:
                panel(m, x + dx, t + 0.635, 0.021, 1.678, 0.25, WHITE)
            m.box(x, -0.153, t + 0.5, 1.26, 0.346, 0.092, WHITE, "stone")
            if k > 0:
                m.poly(
                    [
                        (x - 0.067, -0.237, t + 2.39),
                        (x + 0.067, -0.237, t + 2.39),
                        (x + 0.123, -0.237, t + 2.69),
                        (x - 0.123, -0.237, t + 2.69),
                    ],
                    CREAM,
                    "stone",
                )
    for x in (bay * 4, bay * 8):
        m.box(x, -0.245, z, 0.091, 0.121, h, IRON, "paint")


def build():
    evidence = json.loads(EVIDENCE.with_name("marina-albert.json").read_bytes())
    scene = trimesh.load_scene(SOURCE / "model.glb", process=False)
    out = {}
    for b in json.loads((SOURCE / "report.json").read_bytes())["buildings"]:
        key = b["id"]
        if key not in evidence:
            continue
        m = Geometry()
        group = "Masonry" if "Masonry" in b["faces"] else "District_Masonry"
        i, j = b["faces"][group]
        mesh = scene.geometry[group]
        for a, u, w, h in rectangles(mesh.vertices[mesh.faces[i:j]]):
            align(m, a, u)
            z = a[2]
            if key == "way/509285794":
                royal(m, w, z, h, u)
                continue
            if key == "way/185004156":
                if u[0] < -0.7:
                    mansion(m, w, z, h)
                elif abs(u[0]) < 0.7:
                    panel(m, w / 2, z, w, h, 0.189, WHITE, "plain")
                else:
                    for k in range(1, 8):
                        m.box(
                            w / 2,
                            -0.082,
                            z + k * h / 8,
                            w,
                            0.172,
                            0.105,
                            CREAM,
                            "stone",
                        )
                continue
            if w < 3:
                continue
            if u[0] < -0.71:
                m.box(w / 2, -0.158, z + h - 0.135, w, 0.35, 0.17, IRON, "paint")
                m.box(0.18, -0.119, z, 0.102, 0.246, h, IRON, "paint")
                if key == "way/185004154":
                    portal(m, w * 0.28, z, 1.27, 2.4, 0.246, BLUE)
                    for k in (1, 2):
                        m.box(
                            w / 2, -0.161, z + k * h / 3, w, 0.34, 0.112, CREAM, "stone"
                        )
                else:
                    panel(m, w / 2, z, w, h - 0.15, 0.22, CREAM, "plain")
                    count = max(1, round(w / 7.85))
                    bay = w / count
                    for n in range(count):
                        x = n * bay
                        shutter(
                            m,
                            x + 0.39 * bay,
                            z,
                            0.59 * bay,
                            3.6,
                            (134, 137, 136),
                            0.246,
                        )
                        portal(m, x + 0.83 * bay, z, 1.18, 2.31, 0.261, BLUE)
                        panel(m, x + 0.5 * bay, z + 3.87, bay - 0.48, 0.84, 0.25, BLUE)
                        panel(
                            m, x + 0.5 * bay, z + 3.93, bay - 0.56, 0.051, 0.26, WHITE
                        )
            elif w > 8:
                m.box(w / 2, -0.118, z + h - 0.2, w, 0.249, 0.174, IRON, "paint")
        if not m.parts:
            raise ValueError(key)
        m.angles = [0]
        out[key] = m
    if out.keys() != evidence.keys():
        raise ValueError("Missing Albert Road South IDs")
    return out
