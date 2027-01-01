"""Stage Above Bar using the exact Three.js cut, retaining inherited vertex data."""

import json
import subprocess
from pathlib import Path

import bpy
import export
import numpy as np
from exclude_union import array
from photo_mirror import flat_normals
from precinct_export import read, retain_faces

OUT = Path("unreal/CityForge/Saved/Parade")
BASE = Path("runs/parade/SurveyStation06")
CUT = ["node", "demo/grove/parade-cut.mjs"]


def retire():
    scene = read(BASE / "surfaces.json")
    if scene != read(Path("runs/station/fit/SurveyStation06/surfaces.json")):
        raise ValueError("Unexpected parent inventory")
    names = json.loads(subprocess.check_output([*CUT, "--list"]))
    catalog = {}
    for folder in ("Centre", "Portrait", "Precinct", "Tower", "Benchmark"):
        src = OUT.parent / folder
        index = read(src / ("replaced.json" if folder == "Centre" else "manifest.json"))
        for item in index["files"] if isinstance(index, dict) else index:
            p = src / item["file"]
            catalog[p.stem] = p, item
    records = []
    for label, (name, _, count) in scene.items():
        if name not in names:
            continue
        p, item = catalog[name]
        if export.digest(p) != item["sha256"]:
            raise ValueError(p)
        raw = p.read_bytes()
        xyz = array(raw, "Vertices").reshape(-1, 3, 3).copy()
        pos = (xyz[:, :, [0, 2, 1]] / 100).astype("<f4")
        pos[:, :, 2] *= -1
        pos.tofile(OUT / "input.bin")
        offsets = json.loads(subprocess.check_output([*CUT, name]))
        mask = np.fromfile(OUT / "cut.bin", "u1").astype(bool)
        if not mask.any() and not offsets:
            continue
        for i, e, n in offsets:
            xyz.reshape(-1, 3)[i, :2] = np.float32([e * 100, n * 100])
        path = OUT / ("SM_AB_" + name.removeprefix("SM_") + ".fbx")
        record = retain_faces(path, label, p, item, raw, xyz, mask)
        if len(xyz) != item["triangles"]:
            raise ValueError(name)
        record.update(parent_count=count, shifted=len(offsets))
        old = array(raw, "Normals").reshape(-1, 3, 3)
        new = array(path.read_bytes(), "Normals").reshape(-1, 3, 3)
        unchanged = ~mask.copy()
        for i, *_ in offsets:
            unchanged[i // 3] = False
        if not np.allclose(old[unchanged], new[unchanged[~mask]], atol=1e-5):
            raise ValueError("Retained normals " + name)
        print(name, count, len(xyz), record["removed"], len(offsets), flush=True)
        records.append(record)
    if sum(r["removed"] for r in records) != 23978:
        raise ValueError("Street cut changed")
    return records


def additions():
    for role, n in read(OUT / "batches.json")["counts"].items():
        data = np.fromfile(OUT / (role + ".bin"), "<f4").reshape(n, 3, 8)
        if not np.isfinite(data).all():
            raise ValueError(role)
        xyz = data[:, :, :3]
        p = (xyz * 100).astype("d")
        area = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)
        keep = area > 0.0001
        rgba = np.ones((int(keep.sum()), 3, 4), "f")
        rgba[:, :, :3] = data[keep, :, 3:6]
        if rgba.min() < 0 or rgba.max() > 1:
            raise ValueError(role)
        file = OUT / ("SM_AB_" + role + ".fbx")
        record = export.export_piece(
            file,
            xyz[keep],
            rgba,
            role,
            surface_uv=data[keep, :, 6:] if role.startswith("sign") else None,
        )
        if role.startswith("sign"):
            texture = OUT / ("T_AB_" + role + ".png")
            record["atlas"] = {"file": texture.name, "sha256": export.digest(texture)}
        print(role, n, record["triangles"], flush=True)
        yield record


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    with flat_normals():
        records = retire()
        records.extend(additions())
    (OUT / "manifest.json").write_text(json.dumps(records, indent=2))


if __name__ == "__main__":
    main()
