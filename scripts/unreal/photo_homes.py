"""Photo-led trim for the v2 terrace frontages, in ENU metres.
See studies/ocean-village/photo-homes.md for the limits of group evidence.
"""

import hashlib
import json
import math

import trimesh
from frontages import MODEL, REPORT
from marina_homes import DARK, IVORY, V2, WHITE, ZINC, orient, strip
from photo_captains import frontage
from union_castle import Geometry


def garage(m, x, z, span, step):
    # Keep the v2 horizontal joints and centre lock visible between coffers.
    dx = (span - 0.16) / 4
    dz = 0.15 * step
    for j in range(6):
        for i in range(4):
            cx = x + (i - 1.5) * dx
            bottom = z + j * dz
            strip(m, cx, bottom + 0.034, dx - 0.062, dz - 0.068, 0.074, (23, 45, 76))
            strip(m, cx, bottom + 0.055, dx - 0.104, dz - 0.11, 0.079, (49, 82, 128))
            strip(m, cx, bottom + 0.04, dx - 0.094, 0.015, 0.081, (85, 113, 153))
    m.box(x, -0.088, z + 0.019, span - 0.116, 0.036, 0.046, DARK, "paint")


def captains(m, no, z, w, step):
    # The three-storey rows have paired cream tympana on the middle
    # storey, including the garage variants. Use the existing light widths.
    radius = min(1.35, w * 0.32) / 2 + 0.03
    for x in (0.27 * w, 0.73 * w):
        spring = z + step * 1.82 + 0.113
        m.poly(
            [
                (
                    x + radius * math.cos(t * math.pi / 16),
                    -0.072,
                    spring + radius * 0.81 * math.sin(t * math.pi / 16),
                )
                for t in range(17)
            ],
            IVORY,
            "paint",
        )
    # Keep the door-side lean-to clear. Only cover ground floor windows
    # where the street photos support a garage bay in this block.
    blue = (42, 68, 114)
    red = (149, 40, 47)
    colour = {
        65: blue,
        66: blue,
        69: blue,
        70: red,
        71: red,
        72: (110, 48, 53),
        74: (114, 164, 179),
        75: blue,
        76: DARK,
        93: blue,
    }.get(no)
    if colour is None or w < 3.9:
        return
    x = 0.32 * w
    width = min(2.25, 0.49 * w)
    h = min(2.18, step * 0.89)
    m.box(x, -0.104, z, width + 0.13, 0.21, step * 1.07, (156, 83, 60), "brick")
    strip(m, x, z, width, h, 0.218, DARK)
    strip(m, x, z + 0.03, width - 0.092, h - 0.074, 0.223, colour)
    for j in range(1, 24):
        strip(
            m,
            x + (j / 24 - 0.5) * (width - 0.092),
            z + 0.032,
            0.009,
            h - 0.08,
            0.229,
            tuple(round(c * 0.67) for c in colour),
        )
    m.box(x, -0.238, z + 0.77, 0.148, 0.038, 0.035, ZINC, "paint")


def detail(scene, row, fronts=False):
    m = Geometry()

    def panels(key):
        if key not in row["faces"]:
            return []
        mesh = scene.geometry[key]
        start, end = row["faces"][key]
        return mesh.vertices[mesh.faces[start:end:2]][:, :, [0, 2, 1]] * [1, -1, 1]

    street = row["address"].partition(" ")[2]
    raised = street in {"Andes Close", "Alcantara Crescent"}
    small = street == "Captains Place"
    doors = []
    for a, b, c in panels("Glass"):
        w = orient(m, a, b)
        if abs(w - 0.63) < 0.002:
            doors.append((a + b) / 2)
            step = 5 * (c[2] - a[2])
            z = a[2] - 0.53 * step
            # Door frame quirk, weather bar and recessed threshold.
            for side in [-1, 1]:
                m.box(
                    w / 2 + side * 0.45,
                    -0.07,
                    z + 0.01,
                    0.03,
                    0.028,
                    0.8 * step,
                    WHITE,
                    "paint",
                )
            m.box(w / 2, -0.041, z + 0.016, 0.84, 0.109, 0.042, ZINC, "paint")
            m.box(w / 2, -0.025, z + 0.072, 0.813, 0.055, 0.038, DARK, "paint")
        else:
            # Drip edge under the projecting sill.
            m.box(w / 2, -0.115, a[2] - 0.126, w + 0.15, 0.064, 0.038, DARK, "paint")
            normal = (b - a)[:2][::-1] * [1, -1] / w
            if not (raised or small) and any(
                abs((a[:2] - p[:2]) @ normal - 0.327) < 0.002 for p in doors
            ):
                for side in [-1, 1]:
                    x = w / 2 + side * 0.55 * w / (2 * 0.49)
                    m.box(
                        x,
                        0.046,
                        a[2] - 0.061,
                        0.072,
                        0.112,
                        c[2] - a[2] + 0.121,
                        IVORY,
                        "paint",
                    )

    for a, b, c in panels("Masonry"):
        w = orient(m, a, b)
        h = c[2] - a[2]
        if w < 2.4 or h < 3 or abs(a[2] - b[2]) > 0.001:
            continue
        t = (b - a)[:2] / w
        n = t[::-1] * [1, -1]
        if not any(
            abs(d @ n - 0.08) < 0.002 and 0 < d @ t < w
            for d in (p[:2] - a[:2] for p in doors)
        ):
            continue
        z = a[2]
        step = h / (4 if raised else 2 if row["height"] < 8.8 else 3)
        # Rounded gutter clipped to the exposed fascia, with an outlet collar.
        for j in range(5):
            points = []
            for x, k in [(0, j), (w, j), (w, j + 1), (0, j + 1)]:
                theta = math.pi * k / 5
                points.append(
                    (
                        x,
                        -0.229 + 0.054 * math.cos(theta),
                        z + h - 0.08 - 0.054 * math.sin(theta),
                    )
                )
            m.poly(points, DARK, "paint")
        m.box(0.107, -0.161, z + h - 0.208, 0.119, 0.211, 0.088, DARK, "paint")
        if small and frontage(m, int(row["address"].split()[0]), w, z, h, fronts):
            continue
        if small and row["height"] >= 8.8:
            captains(m, int(row["address"].split()[0]), z, w, step)
        if street == "Atlantic Close" and w > 3.15:
            garage(m, 0.32 * w, z, min(2.7, 0.57 * w), step)
        if street == "Pacific Close" and w > 3.15:
            # Landward photographs show white doors with fine vertical ribs.
            width = min(2.7, 0.57 * w) - 0.115
            x = 0.32 * w
            strip(m, x, z + 0.025, width, 0.92 * step - 0.033, 0.078, WHITE)
            for j in range(1, 25):
                strip(
                    m,
                    x + (j / 25 - 0.5) * width,
                    z + 0.04,
                    0.009,
                    0.92 * step - 0.08,
                    0.083,
                    (188, 188, 183),
                )
        if raised and w > 3.15:
            x = 0.79 * w
            for j in range(13):
                level = z + step * (1 - j / 13)
                m.box(
                    x,
                    -0.26 * (j + 1),
                    level - 0.042,
                    1.19,
                    0.04,
                    0.044,
                    (197, 188, 169),
                    "stone",
                )
                for side in [-1, 1]:
                    m.box(
                        x + side * 0.56,
                        -0.26 * (j + 0.62),
                        level - 0.013,
                        0.018,
                        0.019,
                        0.774,
                        DARK,
                        "paint",
                    )
    m.angles = [0]
    return m


def build(fronts=False):
    for name, digest in [("model.glb", MODEL), ("report.json", REPORT)]:
        with (V2 / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Requires original v2 {name}")
    scene = trimesh.load_scene(V2 / "model.glb", process=False)
    rows = json.loads((V2 / "report.json").read_bytes())["buildings"]
    return {
        b["id"]: detail(scene, b, fronts)
        for b in rows
        if b["model"] in {"Terrace study", "Quayside row"}
    }
