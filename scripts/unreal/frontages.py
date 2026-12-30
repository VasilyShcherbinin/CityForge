"""Fit inferred joinery to generic v2 openings around the marina, St Mary's and Woolston.

Run from the repo root in the Blender Python environment with trimesh installed.
Pass the directory containing v2 model.glb and report.json as the sole argument.
Geometry is additive. No buildings are moved and the inferred details are not
photo observations. Keep the IDs and face counts with the generated assets.
"""

import json
import random
import sys
from pathlib import Path

import numpy as np

MODEL = "3a28ec39b4096795c4d3469f0e3c01ca8d326fe71f323958e55da01eee8199ea"
REPORT = "06d7bb8ff83646a7e9b389c7b470a7977142f2317a6c79a40098b06bf259cf71"
BLOCK = "Apartment or campus block"
UNION = "way/184359502"  # 100 Canute Road now has its own model.
OUT = Path("unreal/CityForge/Saved/Frontages").resolve()
STONE = (179, 173, 156)
LEAD = (59, 65, 66)
FRAMES = [(198, 199, 192), (156, 156, 149), (184, 182, 166), (101, 117, 120)]


def selected(row):
    x, y = row["target"]
    pilot = (-535 < x < 100 and -180 < y < 430) or (-475 < x < -165 and 645 < y < 975)
    extended = (-510 < x < 250 and 430 <= y < 1400) or (
        560 < x < 1180 and -260 < y < 1050
    )
    return (
        row.get("id") != UNION
        and row["model"] in {BLOCK, "Street block", "Shopfront"}
        and row.get("evidence") != "Individual study"
        and "District_Glass" in row["faces"]
        and (pilot or (extended and row["model"] != "Shopfront"))
    )


def rectangles(triangles):
    """Recover streets.panel quads in ENU. Ignore any clipped or non-panel faces."""
    t = triangles[:, :, [0, 2, 1]].copy()
    t[:, :, 1] *= -1
    i = 0
    while i + 1 < len(t):
        a, b, c = t[i]
        u, v = b - a, c - b
        if (
            abs(u[2]) < 0.001
            and v[2] > 0.01
            and np.linalg.norm(v[:2]) < 0.001
            and np.max(abs(t[i + 1] - [a, c, a + v])) < 0.001
        ):
            width = np.linalg.norm(u)
            if width > 0.01:
                yield a, u / width, width, v[2]
            i += 2
        else:
            i += 1


class Trim:
    def __init__(self):
        self.quads = []
        self.colours = []

    def align(self, origin, tangent):
        self.origin = origin
        self.tangent = tangent
        self.normal = np.array([tangent[1], -tangent[0], 0.0])

    def strip(self, x, z, w, h, depth, colour, back=None):
        """Extrude a front panel back to its supporting wall, omitting hidden back."""
        front = [
            (x, z, depth),
            (x + w, z, depth),
            (x + w, z + h, depth),
            (x, z + h, depth),
        ]
        self.quads.append(front)
        self.colours.append(colour)
        if back is not None:
            for a, b in zip(front, front[1:] + front[:1]):
                self.quads.append([b, a, (*a[:2], back), (*b[:2], back)])
                self.colours.append(colour)

    def finish(self):
        x, z, d = np.array(self.quads).transpose(2, 0, 1)[:, :, :, None]
        points = self.origin + x * self.tangent + z * [0, 0, 1] + d * self.normal
        tri = points[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3, 3).astype("f")
        return tri, np.repeat(np.array(self.colours, dtype=np.uint8), 2, axis=0)


def window(trim, w, h, frame, rng, block):
    # The existing pane stays visible 73 mm behind the face of the new frame.
    # All depths are relative to the actual glass plane, not a building centroid.
    s = trim.strip
    edge = min(0.067, w * 0.05)
    sill = LEAD if block else STONE
    s(-edge, -edge, w + 2 * edge, edge, 0.073, frame)
    s(-edge, h, w + 2 * edge, edge, 0.073, frame)
    for x in (-edge, w):
        s(x, 0, edge, h, 0.073, frame)
        # reveal and return
        for dx in (0, edge):
            trim.quads.append(
                [
                    (x + dx, 0, -0.05),
                    (x + dx, h, -0.05),
                    (x + dx, h, 0.073),
                    (x + dx, 0, 0.073),
                ]
            )
            trim.colours.append(frame)
    overhang = 0.009 if block else 0.046
    s(
        -edge - overhang,
        -edge - 0.083,
        w + 2 * (edge + overhang),
        0.083,
        0.17,
        sill,
        -0.051,
    )
    s(-edge, h + edge, w + 2 * edge, 0.059, 0.10, LEAD, -0.051)
    if not block:
        s(-0.14, h + edge, w + 0.28, 0.145, 0.042, STONE, -0.051)
    if w > 1.14:
        splits = (0.25, 0.5, 0.75) if w >= 4 else (0.33, 0.67) if w > 2.05 else (0.5,)
        for fraction in splits:
            s(w * fraction - 0.029, 0, 0.058, h, 0.051, frame)
    rail = 0.74 * h if block else (h + 0.12) * 0.30 / 0.59 - 0.06 + 0.0325
    s(0, rail - 0.039, w, 0.078, 0.037, frame)
    if rng.random() < 0.43:
        # Partly lowered blinds in a subset of panes, behind the raised sash.
        drop = rng.uniform(0.12, 0.73 if block else 0.41) * h
        s(
            0,
            h - drop,
            w,
            drop,
            0.009,
            rng.choice([(97, 92, 80), (124, 122, 112), (85, 92, 93)]),
        )
        s(0, h - drop, w, 0.023, 0.015, LEAD)
        if block and drop > 0.55:
            for z in np.arange(h - drop + 0.11, h - 0.04, 0.105):
                s(0, z, w, 0.014, 0.014, (69, 73, 70))


def entrance(trim, w, h, block):
    s = trim.strip
    for x in (-0.12, w):
        s(x, 0, 0.12, h, 0.106, STONE, -0.045)
    s(-0.20, h, w + 0.40, 0.13, 0.29, STONE, -0.045)
    s(-0.22, h + 0.13, w + 0.44, 0.04, 0.32, LEAD, -0.045)
    if block:
        # Two-leaf glazed entrance and thin supported aluminium canopy.
        for x in (0, w / 2 - 0.042, w - 0.084):
            s(x, 0, 0.084, h, 0.11, LEAD, -0.015)
        for z in (0.06, 0.97, 2.02):
            s(0, z, w, 0.10, 0.119, LEAD, -0.02)
        for side in (-1, 1):
            s(w / 2 + side * 0.15 - 0.018, 0.81, 0.036, 0.49, 0.174, STONE, 0.063)
        s(-0.26, h + 0.058, w + 0.52, 0.126, 1.095, LEAD, 0.115)
        s(-0.26, h + 0.034, w + 0.52, 0.024, 1.108, STONE, 0.11)
        for x in (-0.041, w - 0.036):
            s(x, h - 0.11, 0.077, 0.144, 0.98, LEAD, 0.095)
    else:
        for x in (0.09, w * 0.5 + 0.03):
            for z, high in [(0.1, 0.30), (0.47, 0.46)]:
                s(x, z * h, w * 0.5 - 0.12, high * h, 0.028, LEAD, 0)
        s(0.072 * w, 0.46 * h, 0.043, 0.28, 0.097, STONE, 0)


def eaves(trim, w, h, drain):
    """Cap exposed walls with a folded fascia. Keep drains clear of openings."""
    s = trim.strip
    s(0, h - 0.19, w, 0.181, 0.14, LEAD, -0.018)
    s(0, h - 0.035, w, 0.046, 0.185, STONE, -0.019)
    if drain:
        s(0.18, 0.04, 0.094, h - 0.2, 0.136, LEAD, 0.024)
        for z in np.arange(0.26, h - 0.45, 1.8):
            s(0.165, z, 0.124, 0.042, 0.152, (117, 121, 120), -0.01)
        s(0.14, h - 0.43, 0.18, 0.24, 0.19, LEAD, -0.01)


def detail(row, triangles):
    rng = random.Random(row["id"])
    frame = rng.choice(FRAMES)
    block = row["model"] == BLOCK
    trim = Trim()

    def panels(name):
        lo, hi = row["faces"].get("District_" + name, (0, 0))
        return rectangles(triangles[name][lo:hi])

    glass = list(panels("Glass"))
    for a, u, w, h in glass:
        # Skip shop displays, entrance lights and low ground-floor panes.
        if a[2] - row["ground"] < 0.44 or not (
            0.75 < w < (5.5 if block else 4) and 0.85 < h < 3
        ):
            continue
        if (
            row["model"] == "Shopfront"
            and a[2] - row["ground"] - row.get("street_lift", 0) < 0.44
        ):
            continue
        trim.align(a, u)
        window(trim, w, h, frame, rng, block)
        # Transform each opening in its own local coordinates.
        yield "window", trim.finish()
        trim = Trim()
    if row["model"] != "Shopfront":
        for a, u, w, h in panels("Joinery"):
            if abs(a[2] - row["ground"]) < 0.01 and 0.86 < w < 3.2 and 1.9 < h < 2.65:
                trim.align(a, u)
                entrance(trim, w, h, block)
                yield "entrance", trim.finish()
                break
    # citywide.frontage / blocks.build put a shallow cap on exposed edges.
    # Reuse those exact limits, rather than generalising across party walls.
    for a, u, w, h in panels("Stonework" if block else "Joinery"):
        if abs(h - (0.24 if block else 0.16)) > 0.001 or w < 2.0:
            continue
        height = a[2] - row["ground"] + h
        if height < 2.5:
            continue
        trim = Trim()
        trim.align(a - [0, 0, height - h], u)
        drain = w > 6 and all(
            abs((b - a) @ trim.normal) > 0.16
            or v @ u < 0.999
            or (b - a) @ u > 0.49
            or (b - a) @ u + span < 0
            for b, v, span, _ in glass
        )
        eaves(trim, w, height, drain)
        yield "fascia", trim.finish()


def main(source):
    import bpy
    import trimesh
    from export import LIMIT, digest, export_piece

    report = json.loads((source / "report.json").read_text(encoding="utf-8"))
    glb = source / "model.glb"
    if (
        digest(source / "report.json") != REPORT
        or report["glb_sha256"] != MODEL
        or digest(glb) != MODEL
        or report["errors"]
    ):
        raise ValueError("Expected verified Southampton v2 model and report")
    scene = trimesh.load_scene(glb, process=False)
    meshes = {
        k: scene.geometry["District_" + k].triangles
        for k in ("Glass", "Joinery", "Stonework")
    }
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    OUT.mkdir(exist_ok=True, parents=True)
    counts = {}
    parts = []
    for row in report["buildings"] + report["extension"]:
        if selected(row):
            for kind, part in detail(row, meshes):
                counter = counts.setdefault(
                    row["id"], {"window": 0, "entrance": 0, "fascia": 0}
                )
                counter[kind] += 1
                parts.append(part)
    tri, col = (np.concatenate(arr) for arr in zip(*parts, strict=True))
    print(len(counts), "buildings,", len(tri), "triangles", flush=True)
    files = []
    for i in range(0, len(tri), LIMIT):
        xyz = tri[i : i + LIMIT]
        srgb = col[i : i + LIMIT].astype("f") / 255
        rgba = np.ones((len(xyz), 3, 4), dtype="f")
        rgba[:, :, :3] = np.where(
            srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4
        )[:, None, :]
        files.append(
            export_piece(
                OUT / f"SM_CF_Trim_{i // LIMIT:02d}.fbx", xyz, rgba, "TrimStone"
            )
        )
    manifest = {
        "model": MODEL,
        "units": "cm",
        "buildings": counts,
        "triangles": len(tri),
        "files": files,
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
