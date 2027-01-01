"""Replace the surveyed station plates in the active mixed-use batches."""

import json
from pathlib import Path

import bpy
import export
import numpy as np
from exclude_union import array, face_keys, matching
from photo_mirror import flat_normals
from precinct_export import new_meshes, read, retain_faces
from union_castle import Geometry

SAVED = Path("unreal/CityForge/Saved")
OUT = SAVED / "Station"
BASE = Path("runs/station/SurveyTower02")
ID = "way/190710068"


def retire():
    scene = read(BASE / "surfaces.json")
    survey = SAVED / "Survey"
    files = read(survey / "manifest.json")["files"]
    catalogue = {Path(i["file"]).stem: (survey, i) for i in files}
    for folder, name in [("Centre", "replaced"), ("Precinct", "manifest")]:
        src = SAVED / folder
        for i in read(src / (name + ".json")):
            catalogue[Path(i["file"]).stem] = src, i
    before = []
    retained = []
    for role, (start, end) in read(survey / "index.json")[ID]["faces"].items():
        actor = "SM_CF_Survey_" + role
        active, _, count = scene[actor]
        directory, item = catalogue[active]
        path = directory / item["file"]
        source = catalogue[actor][1]
        original = survey / source["file"]
        for p, entry in [(original, source), (path, item)]:
            if export.digest(p) != entry["sha256"]:
                raise ValueError(p)
        v = array(original.read_bytes(), "Vertices").reshape(-1, 3, 3)[start:end]
        target = face_keys(v)
        raw = path.read_bytes()
        xyz = array(raw, "Vertices").reshape(-1, 3, 3)
        hits = matching(xyz, target, v.min((0, 1)), v.max((0, 1)))
        if len(xyz) != count or face_keys(xyz[hits]) != target:
            raise ValueError((actor, count, len(xyz), len(hits), end - start))
        before.append(v)
        mask = np.zeros(count, dtype=bool)
        mask[hits] = True
        dest = OUT / f"SM_PS_Survey_{role}.fbx"
        retained.append(retain_faces(dest, actor, path, item, raw, xyz, mask))
    np.save(OUT / "before.npy", np.concatenate(before) / 100)
    return retained


def main():
    import police_station as station

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    OUT.mkdir(parents=True, exist_ok=True)
    m = Geometry()
    with flat_normals():
        files = retire()
        station.build(m)
        if m.angles != [0]:
            raise ValueError(m.angles)
        np.save(
            OUT / "after.npy",
            np.array([v for parts in m.parts.values() for v, _ in parts], dtype="f"),
        )
        files.extend(new_meshes(m, OUT, "SM_PS"))
    (OUT / "manifest.json").write_text(json.dumps(files, indent=2))


if __name__ == "__main__":
    main()
