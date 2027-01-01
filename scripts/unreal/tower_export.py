"""Replace only the two v2 clock tower IDs and the Portrait cap."""

import json
from collections import Counter
from pathlib import Path

import bpy
import civic_tower
import export
import numpy as np
import trimesh
from exclude_union import array, face_keys, matching, subtract
from frontages import MODEL, REPORT
from photo_mirror import flat_normals
from portrait_guildhall import bell_roof
from union_castle import Geometry

ROOT = Path("unreal/CityForge")
GLB = Path("runs/v2/glb/CityForge")
OUT = ROOT / "Saved/Tower"
BASE = Path("runs/precinct/SurveyPrecinct03")
IDS = ("way/251430771", "way/251430777")


def targets():
    if (
        export.digest(GLB / "model.glb") != MODEL
        or export.digest(GLB / "report.json") != REPORT
    ):
        raise ValueError("Wrong v2 release")
    scene = trimesh.load_scene(GLB / "model.glb", process=False)
    rows = json.loads((GLB / "report.json").read_bytes())["extension"]
    faces = []
    for row in rows:
        if row["id"] not in IDS:
            continue
        for name, (i, j) in row["faces"].items():
            if name == "Foundations":
                continue
            v = scene.geometry[name].triangles[i:j, :, [0, 2, 1]].astype("f")
            v[:, :, 1] *= -1
            faces.append(v * 100)
    m = Geometry()
    bell_roof(m)
    for parts in m.parts.values():
        faces.append(np.array([v for v, _ in parts], dtype="f") * 100)
    return np.concatenate(faces)


SOURCES = {
    "CF_Outer_paint_00": 2776,
    "CF_Outer_stone_01": 370,
    "SM_P_paint": 200,
    "SM_P_stone": 12,
}


def retained():
    scene = json.loads((BASE / "surfaces.json").read_bytes())
    sources = {}
    for directory, index in [("Centre", "replaced"), ("Portrait", "manifest")]:
        folder = ROOT / "Saved" / directory
        for item in json.loads((folder / (index + ".json")).read_bytes()):
            path = folder / item["file"]
            sources[path.stem] = (path, item)
    v = targets()
    target = face_keys(v)
    np.save(OUT / "before.npy", v / 100)
    matches = Counter()
    files = []
    for actor, n in SOURCES.items():
        name, _, count = scene[actor]
        path, item = sources[name]
        if export.digest(path) != item["sha256"]:
            raise ValueError(path)
        raw = path.read_bytes()
        xyz = array(raw, "Vertices").reshape(-1, 3, 3)
        hit = matching(xyz, target, v.min((0, 1)), v.max((0, 1)))
        if len(hit) != n or len(xyz) != count:
            raise ValueError((actor, len(hit), count))
        matches.update(face_keys(xyz[hit]))
        role = "paint" if "paint" in name else "stone"
        dest = OUT / ("SM_T_" + actor + ".fbx")
        kept = subtract(dict(item, role=role), xyz, raw, hit, destination=dest)
        files.append(
            dict(
                kept,
                replaces=actor,
                previous=name,
                original=str(path),
                source=item["sha256"],
            )
        )
    if matches != target:
        raise ValueError("Incomplete or ambiguous tower replacement")
    return files


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    OUT.mkdir(parents=True, exist_ok=True)
    with flat_normals():
        files = retained()
        base = ROOT / "Content/CityForge/SurveyPrecinct03/ground.bin"
        (OUT / "ground.bin").write_bytes(civic_tower.drive_grid(base.read_bytes()))
        m = Geometry()
        civic_tower.build(m)
        if m.angles != [0]:
            raise ValueError("Frame")
        np.save(
            OUT / "after.npy",
            np.array([v for parts in m.parts.values() for v, _ in parts], dtype="f"),
        )
        for role, parts in m.parts.items():
            xyz, rgb = map(np.array, zip(*parts))
            xyz = xyz.astype("f")
            if not np.isfinite(xyz).all() or rgb.min() < 0 or rgb.max() > 255:
                raise ValueError(role)
            area = np.linalg.norm(
                np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0]), axis=1
            )
            if area.min() < 1e-7:
                raise ValueError((role, xyz[area.argmin()]))
            c = rgb.astype("f") / 255
            rgba = np.ones((len(xyz), 3, 4), "f")
            rgba[:, :, :3] = np.where(
                c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4
            )[:, None, :]
            files.append(export.export_piece(OUT / f"SM_T_{role}.fbx", xyz, rgba, role))
    (OUT / "manifest.json").write_text(json.dumps(files, indent=2))
    print([(f["file"], f["triangles"]) for f in files])


if __name__ == "__main__":
    main()
