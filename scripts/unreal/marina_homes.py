"""Townhouse detail for the original Southampton v2 release in ENU metres ODN.

Keep the release's fitted roof, stairs, footprint, door positions and opening
cadence. Read the actual face spans (including stepped and angled walls)
instead of regenerating from a newer version of the OSM footprints. The
front of each detail is local -Y. See marina-homes.json for photo scope.
"""

import hashlib
import json
import math
from pathlib import Path

import numpy as np
import trimesh
from frontages import MODEL, REPORT
from union_castle import Geometry

V2 = Path("runs/v2/glb/CityForge")
IVORY = (228, 224, 211)
DARK = (48, 51, 53)
ZINC = (91, 95, 95)
OAK = (112, 65, 40)
BRASS = (181, 145, 79)
NAVY = (39, 64, 100)
WHITE = (238, 233, 219)
WARM = (207, 181, 142)
GLASS = (59, 86, 99)


def strip(m, x, z, w, h, depth, color, role="paint"):
    a, b = x - w / 2, x + w / 2
    m.poly(
        [(a, -depth, z), (b, -depth, z), (b, -depth, z + h), (a, -depth, z + h)],
        color,
        role,
    )


def orient(m, a, b):
    dx, dy = (b - a)[:2]
    m.angles = [0, (math.atan2(dy, dx), *a[:2])]
    return math.hypot(dx, dy)


def arch(m, x, z, r, depth, color):
    for i in range(12):
        arc = []
        for j, d in [(i, r + 0.08), (i + 1, r + 0.08), (i + 1, r), (i, r)]:
            t = math.pi * j / 12
            arc.append((x + d * math.cos(t), -depth, z + d * 0.63 * math.sin(t)))
        m.poly(arc, color, "stone")


def sash(m, z, w, h, seed, bay=False):
    # V2 glass origin. Set blind just forward of the opaque pane but
    # behind the existing 13 mm projecting bars. Paint the exposed returns.
    if seed % 4:
        drop = h * (0.09, 0.17, 0.27, 0.36)[seed // 4 % 4]
        strip(
            m,
            w * 0.5,
            z + h - drop,
            w - 0.03,
            drop,
            0.006,
            (163, 157, 141) if seed % 2 else (119, 129, 128),
        )
        strip(m, w * 0.5, z + h - drop, w - 0.03, 0.024, 0.009, ZINC)
    for x in [0, w]:
        m.box(x, -0.012, z - 0.03, 0.067, 0.092, h + 0.08, WHITE, "paint")
    m.box(w * 0.5, -0.006, z + h - 0.015, w + 0.073, 0.095, 0.069, IVORY, "paint")
    strip(m, w * 0.5, z, w, 0.024, 0.02, DARK)
    # Narrow lights in projecting oriels and broad clerestory strips.
    if w > 1.75:
        for x in [0.25 * w, 0.75 * w]:
            m.box(x, -0.016, z, 0.044, 0.053, h, WHITE, "paint")
    if bay:
        m.box(w * 0.5, -0.056, z - 0.131, w + 0.25, 0.21, 0.068, IVORY, "paint")
        m.box(w * 0.5, -0.02, z + h + 0.054, w + 0.23, 0.146, 0.055, ZINC, "plain")
        # Return lights over the flat sides of the v2 white projecting box.
        half = 0.55 * w / (2 * 0.49)
        for side in [-1, 1]:
            m.angles.append((side * math.pi / 2, w / 2 + side * (half + 0.012), 0.225))
            strip(m, 0, z - 0.032, 0.353, h + 0.064, 0.002, IVORY)
            strip(m, 0, z, 0.282, h, 0.009, GLASS, "glass")
            strip(m, 0, z + 0.65 * h - 0.06, 0.282, 0.045, 0.017, IVORY)
            m.angles.pop()


def entrance(m, z, step, small, raised, seed):
    # Origin on threshold, 80 mm proud of brick.
    h = 0.80 * step
    colour = [OAK, DARK, NAVY][seed % 3]
    strip(m, 0, z, 0.85, h, 0.004, colour)
    strip(m, 0, z + step * 0.53, 0.63, step * 0.20, 0.009, GLASS, "glass")
    for x in [-0.19, 0, 0.19]:
        strip(m, x, z + step * 0.53, 0.024, step * 0.20, 0.016, IVORY)
    for x in [-0.184, 0.184]:
        for f, l in [(0.064, 0.258), (0.388, 0.219)]:
            strip(m, x, z + f * h, 0.298, l * h, 0.01, DARK)
            strip(m, x, z + f * h + 0.026, 0.25, l * h - 0.052, 0.017, colour)
    m.box(0, -0.034, z + h * 0.338, 0.242, 0.035, 0.064, BRASS, "plain")
    strip(m, 0, z + h * 0.338 + 0.016, 0.193, 0.024, 0.056, DARK)
    m.box(0.36, -0.039, z + 0.93, 0.035, 0.064, 0.15, BRASS, "plain")
    m.box(0.312, -0.072, z + 1.033, 0.128, 0.031, 0.026, BRASS, "plain")
    for x in [-0.473, 0.473]:
        m.box(x, 0.005, z, 0.088, 0.148, h + 0.086, IVORY, "paint")
    m.box(0, -0.019, z + h, 1.062, 0.146, 0.088, IVORY, "paint")
    m.box(-0.585, 0.005, z + 1.59, 0.112, 0.159, 0.22, DARK, "plain")
    strip(m, -0.585, z + 1.627, 0.084, 0.143, 0.079, (231, 204, 146))
    roof = z + 0.85 * step
    m.box(0, -0.45, roof - 0.04, 1.425, 0.059, 0.14, IVORY, "paint")
    if small:
        # Shallow tiled lean-to, pale plaster cheeks.
        strip(m, 0, z, 1.33, roof - z, 0.001, IVORY)
        for i in range(5):
            m.box(
                0,
                -0.404 + i * 0.12,
                roof + 0.102 + i * 0.057,
                1.47,
                0.154,
                0.066,
                (118, 82, 63),
                "clay",
            )
    if raised:
        # Second metal rail just inside the stock 13-tread staircase.
        for x in [-0.558, 0.558]:
            for i in range(1, 13):
                if i % 4:
                    m.box(
                        x,
                        0.008 - 0.26 * i,
                        z - step * i / 13,
                        0.023,
                        0.028,
                        0.86,
                        DARK,
                        "plain",
                    )
            for h0 in [0.25, 0.71]:
                m.poly(
                    [
                        (x, 0.03, z + h0),
                        (x, -3.28, z - step + h0 + 0.154),
                        (x, -3.28, z - step + h0 + 0.19),
                        (x, 0.03, z + h0 + 0.036),
                    ],
                    DARK,
                    "plain",
                )


def guard(m, z, w, metal):
    # Crosses and intermediate uprights sit on the outer face of the
    # existing balcony. Tie the fascias into the deck, below the glass.
    m.box(w / 2, 0.011, z - 0.15, w + 0.035, 0.142, 0.146, metal, "paint")
    m.box(w / 2, -0.025, z + 0.886, w + 0.018, 0.086, 0.043, metal, "paint")
    count = max(2, round(w / 1.09))
    dx = w / count
    for i in range(count):
        if i:
            m.box(i * dx, -0.037, z - 0.07, 0.045, 0.068, 1, metal, "paint")
        for j in [0, 1]:
            a, b = 0.06 + 0.72 * j, 0.78 - 0.72 * j
            m.poly(
                [
                    (i * dx, -0.024, z + a),
                    ((i + 1) * dx, -0.024, z + b),
                    ((i + 1) * dx, -0.024, z + b + 0.049),
                    (i * dx, -0.024, z + a + 0.049),
                ],
                metal,
                "paint",
            )


def walls(m, z, w, h, step, front, small, raised, pacific):
    m.box(
        w / 2, -0.151, z + h - 0.163, w, 0.128, 0.11, IVORY if small else DARK, "paint"
    )
    m.box(0.107, -0.101, z, 0.086, 0.098, h - 0.12, DARK, "plain")
    for i in np.arange(0.28, h - 0.18, 2.47):
        m.box(0.107, -0.091, z + i, 0.118, 0.147, 0.05, ZINC, "paint")
    if front and not small and w > 3.15:
        gx = w * 0.32
        gw = min(2.7, w * 0.57)
        for x in [gx - gw / 2, gx + gw / 2]:
            m.box(x, -0.073, z, 0.104, 0.143, 0.92 * step, IVORY, "paint")
        m.box(
            gx,
            -0.096,
            z + 0.92 * step,
            gw + 0.156,
            0.215,
            0.104,
            WARM if raised else IVORY,
            "stone",
        )
        m.box(gx, -0.098, z + 0.4 * step, 0.169, 0.069, 0.061, DARK, "plain")
        for i in range(1, 15):
            x = gx + (gw - 0.2) * (i / 15 - 0.5)
            strip(
                m,
                x,
                z + 0.061,
                0.012,
                0.862 * step,
                0.065,
                (182, 181, 174) if raised else NAVY,
            )
    elif pacific and not front:
        strip(m, w * 0.5, z, w, step, 0.012, IVORY)
    if small and front and w > 3.25:
        arch(m, w * 0.32, z + step * 0.83, 0.723, 0.062, WARM)
    if raised:
        m.box(
            w * 0.5,
            -0.052,
            z + 3 * step - 0.118,
            w,
            0.129,
            0.093,
            WARM if front else DARK,
            "stone",
        )
        if front:
            arch(m, w * 0.79, z + step * 1.825, 0.506, 0.076, WARM)


def detail(scene, row):
    m = Geometry()

    def panels(key):
        if key not in row["faces"]:
            return []
        mesh = scene.geometry[key]
        a, b = row["faces"][key]
        return mesh.vertices[mesh.faces[a:b:2]][:, :, [0, 2, 1]] * [1, -1, 1]

    street = row["address"].partition(" ")[2]
    small = street == "Captains Place"
    raised = street in {"Andes Close", "Alcantara Crescent"}
    pacific = street == "Pacific Close" or row["model"] == "Quayside row"
    seed = int(row["id"].split("/")[1])
    # V2 window glass consists of two triangles per rectangle.
    glass = panels("Glass")
    doors = []
    for i, (a, b, c) in enumerate(glass):
        w = orient(m, a, b)
        h = c[2] - a[2]
        if abs(w - 0.63) < 0.002:
            doors.append((a + b) / 2)
            orient(m, (a + b) / 2, b)
            entrance(m, a[2] - 2.65 * h, 5 * h, small, raised, seed)
        else:
            # Projected glass stands 407 mm off the wall. A door pane
            # precedes it on the same elevation, 80 mm from the wall.
            normal = np.array([b[1] - a[1], a[0] - b[0]]) / w
            bay = not (raised or small) and any(
                abs((a[:2] - door[:2]) @ normal - 0.327) < 0.002 for door in doors
            )
            sash(m, a[2], w, h, seed * 17 + i * 7, bay)
    for a, b, c in panels("Balustrades"):
        guard(m, a[2], orient(m, a, b), DARK if pacific else NAVY)
    # Use actual glass-to-wall offsets to exclude shared party walls.
    masonry = panels("Masonry")
    for a, b, c in masonry:
        w = orient(m, a, b)
        h = c[2] - a[2]
        if w < 2.4 or h < 3 or abs(a[2] - b[2]) > 0.001:
            continue
        t = (b - a)[:2] / w
        n = np.array([t[1], -t[0]])

        def on_face(pt, depth, a=a, n=n, t=t, w=w):
            delta = pt[:2] - a[:2]
            return abs(delta @ n - depth) < 0.002 and 0 < delta @ t < w

        front = any(on_face(p, 0.08) for p in doors)
        if not front and not any(on_face(p, 0.047) for p, _, _ in glass):
            continue
        levels = 4 if raised else (2 if row["height"] < 8.8 else 3)
        walls(m, a[2], w, h, h / levels, front, small, raised, pacific)
    if row["address"] == "84 Captains Place":
        # Segmented east face falls below v2's 2.4 m minimum on all
        # three sections. Restore the missing entrance and upper lights.
        for j in [2, 5]:
            a, b, c = masonry[j]
            t = (b - a) / np.linalg.norm(b - a)
            n = np.array([t[1], -t[0], 0])
            step = (c[2] - a[2]) / 2
            x = a + 1.12 * t
            if j == 2:
                p = x + n * 0.08
                orient(m, p, p + t)
                entrance(m, a[2], step, True, False, seed)
            for i in [1] if j == 2 else [0, 1]:
                p = x + n * 0.047 - t * 0.59
                orient(m, p, p + t)
                z = a[2] + (i + 0.24) * step
                strip(m, 0.59, z, 1.18, 0.58 * step, 0, GLASS, "glass")
                strip(m, 0.59, z, 0.038, 0.58 * step, 0.015, IVORY)
                sash(m, z, 1.18, 0.58 * step, seed + i)
    m.angles = [0]
    return m


def build():
    for name, digest in [("model.glb", MODEL), ("report.json", REPORT)]:
        with (V2 / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Requires original v2 {name}")
    scene = trimesh.load_scene(V2 / "model.glb", process=False)
    rows = json.loads((V2 / "report.json").read_bytes())["buildings"]
    return {
        b["id"]: detail(scene, b)
        for b in rows
        if b["model"] in {"Terrace study", "Quayside row"}
    }
