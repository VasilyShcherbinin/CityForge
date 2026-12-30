"""Subtract Empress Heights from the existing CityDetail assets.

Run with the Blender Python environment and the extracted v2 GLB directory.
Only the envelope and its generated trim are retired. Keep the original
foundation, all neighbouring geometry, and the previous Union Castle edits.
"""

import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from exclude_union import DATA, PROJECT, array, face_keys, matching, subtract
from frontages import MODEL, REPORT, UNION, detail

KEY = "way/31119372"
SAVED = PROJECT / "Saved"
OUT = (SAVED / "EmpressBase").resolve()


def read(file):
    return json.loads(file.read_bytes())


def active_base(release, union):
    # UnionBase kept the original actor labels and swapped the mesh pointers.
    changed = {item["replaces"]: item for item in union["files"]}
    for item in release["files"]:
        actor = Path(item["file"]).stem
        clean = changed.pop(actor, None)
        if clean is None:
            yield DATA, item
        else:
            if clean["triangles"] + clean["removed"] != item["triangles"]:
                raise ValueError(f"UnionBase source mismatch for {actor}")
            yield SAVED / "UnionBase", clean
    if changed:
        raise ValueError(f"Unknown UnionBase actors: {list(changed)}")


def subtract_group(
    inputs, triangles, foundations, destination=OUT, prefix="EmpressBase"
):
    """Require exact identity, winding and multiplicity across every source chunk."""
    from export import digest

    target = face_keys(triangles)
    base = face_keys(foundations)
    if target & base:
        raise ValueError("A face occurs in both the envelope and foundation")
    all_faces = np.concatenate([triangles, foundations])
    lo, hi = all_faces.min((0, 1)), all_faces.max((0, 1))
    removed, retained = Counter(), Counter()
    files = []
    for folder, item in inputs:
        path = folder / item["file"]
        if digest(path) != item["sha256"]:
            raise ValueError(f"Damaged input {path}")
        data = path.read_bytes()
        xyz = array(data, "Vertices").reshape(-1, 3, 3)
        if base:
            retained.update(face_keys(xyz[matching(xyz, base, lo, hi)]))
        hits = matching(xyz, target, lo, hi)
        if hits:
            removed.update(face_keys(xyz[hits]))
            actor = item.get("actor", item.get("replaces", path.stem))
            dest = destination / f"SM_CF_{prefix}_{actor}.fbx"
            result = subtract(item, xyz, data, hits, destination=dest)
            files.append(result | {"actor": actor, "source_sha256": item["sha256"]})
    if removed != target or retained != base:
        raise ValueError(
            f"Missing or ambiguous matches: {removed.total()}/{target.total()} removed, "
            f"{retained.total()}/{base.total()} foundation faces retained"
        )
    return files


def main(source):
    import bpy
    import trimesh
    from export import digest

    model, report = source / "model.glb", source / "report.json"
    release = read(DATA / "manifest.json")
    union = read(SAVED / "UnionBase/manifest.json")
    trim = read(SAVED / "Frontages/manifest.json")
    if (
        digest(model) != MODEL
        or digest(report) != REPORT
        or any(m["model"] != MODEL for m in (release, union, trim))
        or union["id"] != UNION
        or union["removed"] != 272
    ):
        raise ValueError("Use matching v2 release and CityDetail inputs")
    if KEY in read(SAVED / "Urban/relief.json"):
        raise ValueError("Unexpected roof relief for Empress Heights")
    (row,) = [r for r in read(report)["extension"] if r["id"] == KEY]
    scene = trimesh.load_scene(model, process=False)
    parts = {}
    for name, (start, end) in row["faces"].items():
        enu = scene.geometry[name].triangles[start:end, :, [0, 2, 1]].astype("f")
        enu[:, :, 1] *= -1
        parts[name] = enu * 100
    foundations = parts.pop("Foundations")
    shell = np.concatenate(list(parts.values()))
    if len(shell) != 571 or len(foundations) != 94:
        raise ValueError("Unexpected v2 ranges for Empress Heights")

    # Reconstruct this ID's exact, seeded Frontages triangles in source order.
    panels = {
        k: scene.geometry["District_" + k].triangles
        for k in ("Glass", "Joinery", "Stonework")
    }
    pieces = list(detail(row, panels))
    counts = Counter(kind for kind, part in pieces)
    if counts != trim["buildings"][KEY]:
        raise ValueError(f"Frontages counts changed for {KEY}")
    joinery = np.concatenate([xyz for kind, (xyz, rgb) in pieces]) * 100
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    OUT.mkdir(parents=True, exist_ok=True)
    files = subtract_group(active_base(release, union), shell, foundations)
    files += subtract_group(
        ((SAVED / "Frontages", part) for part in trim["files"]),
        joinery,
        foundations[:0],
    )
    summary = {
        "model": MODEL,
        "id": KEY,
        "units": "cm",
        "foundations_retained": len(foundations),
        "envelope_removed": len(shell),
        "trim_removed": len(joinery),
        "openings": counts,
        "removed": len(shell) + len(joinery),
        "triangles": sum(f["triangles"] for f in files),
        "files": files,
    }
    (OUT / "manifest.json").write_text(json.dumps(summary, indent=2) + "\n")
    print("Removed", summary["removed"], "triangles from", len(files), "assets")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
