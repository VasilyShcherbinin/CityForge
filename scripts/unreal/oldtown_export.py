"""Select exact v2 triangle multisets in the live Parade parent, preserving all other corners."""

import json
from collections import Counter
from pathlib import Path

import bpy
import export
import numpy as np
import trimesh
from exclude_union import array, face_keys, matching
from frontages import MODEL, REPORT
from photo_mirror import flat_normals
from precinct_export import new_meshes, retain_faces
from union_castle import Geometry

ROOT = Path("unreal/CityForge")
GLB = Path("runs/v2/glb/CityForge")
OUT = ROOT / "Saved/OldTown"
RUN = Path("runs/oldtown")
BASE = Path("runs/parade/SurveyParade01")
STUDY = Path("studies/old-town")


def read(p):
    return json.loads(p.read_bytes())


def original(scene, row):
    for name, (i, j) in row["faces"].items():
        if name == "Foundations":
            continue
        mesh = scene.geometry[name]
        v = mesh.vertices[mesh.faces[i:j]][:, :, [0, 2, 1]].astype("f")
        v[:, :, 1] *= -1
        yield v


def retain(scene, rows):
    sources = {}
    for directory, index in [
        ("Data", "manifest"),
        ("Saved/SurveyBase", "manifest"),
        ("Saved/PhotoMirror", "replaced"),
        ("Saved/Centre", "replaced"),
        ("Saved/Tower", "manifest"),
        ("Saved/Parade", "manifest"),
    ]:
        folder = ROOT / directory
        files = read(folder / (index + ".json"))
        for item in files if isinstance(files, list) else files["files"]:
            path = folder / item["file"]
            sources[path.stem] = path, item
    parts = {r["id"]: np.concatenate(list(original(scene, r))) * 100 for r in rows}
    v = np.concatenate(list(parts.values()))
    target = face_keys(v)
    hits = Counter()
    for actor, (name, _, count) in read(BASE / "surfaces.json").items():
        if not actor.startswith("CF_Outer_"):
            continue
        if not any(
            actor.startswith("CF_Outer_" + role + "_")
            for role in (
                "brick",
                "paint",
                "tile",
                "plain",
                "stone",
                "ashlar",
                "glass",
                "metal",
                "slate",
                "clay",
                "buff",
            )
        ):
            continue
        path, item = sources[name]
        if export.digest(path) != item["sha256"]:
            raise ValueError(path)
        raw = path.read_bytes()
        xyz = array(raw, "Vertices").reshape(-1, 3, 3)
        found = matching(xyz, target, v.min((0, 1)), v.max((0, 1)))
        if not found:
            continue
        print(actor, len(found), item["role"], flush=True)
        hits.update(face_keys(xyz[found]))
        mask = np.zeros(len(xyz), bool)
        mask[found] = True
        dest = OUT / ("SM_OT_" + actor + ".fbx")
        rec = retain_faces(dest, actor, path, item, raw, xyz, mask)
        yield dict(rec, parent_count=count)
    import old_holyrood

    label = "SM_CF_Boundary_0"
    name, _, count = read(BASE / "surfaces.json")[label]
    path, item = sources[name]
    if export.digest(path) != item["sha256"]:
        raise ValueError(path)
    raw = path.read_bytes()
    xyz = array(raw, "Vertices").reshape(-1, 3, 3)
    mask = old_holyrood.mask(label, xyz / 100)
    if mask.sum() != 840 or len(xyz) != count:
        raise ValueError("Holyrood wall")
    rec = retain_faces(OUT / "SM_OT_boundary.fbx", label, path, item, raw, xyz, mask)
    yield dict(rec, parent_count=count)
    if hits != target:
        raise ValueError(
            (
                "Incomplete removal",
                {k: sum((face_keys(v) - hits).values()) for k, v in parts.items()},
                sum((hits - target).values()),
            )
        )


def prepare():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    OUT.mkdir(parents=True, exist_ok=True)
    if (
        export.digest(GLB / "model.glb") != MODEL
        or export.digest(GLB / "report.json") != REPORT
    ):
        raise ValueError("v2 release required")
    return trimesh.load_scene(GLB / "model.glb", process=False), {
        r["id"]: r for r in read(GLB / "report.json")["extension"]
    }


def assemble(scene, rows):
    import old_high
    import old_holyrood
    import old_landmarks
    import old_quay
    import old_west
    from oldtown_front import choose, elevation

    modules = [old_high, old_west, old_quay, old_holyrood]
    custom = dict.fromkeys(old_landmarks.BUILDERS, old_landmarks)
    replace = set(custom)
    for module in modules:
        custom.update(dict.fromkeys(module.KEYS, module))
        replace.update(getattr(module, "REPLACE", set()))
    register = {}
    for f in sorted(STUDY.glob("*.json")):
        if f.stem == "review":
            continue
        entries = read(f)
        if register.keys() & entries.keys():
            raise ValueError(f)
        register.update(entries)
    ids = read(RUN / "baseline.json")["ids"]
    if set(register) != set(ids):
        raise ValueError("Out of bounds")
    m = Geometry()
    mesh = {}
    triangles = []
    for i, key in enumerate(ids, 1):
        e = register.get(key, {})
        before = {r: len(v) for r, v in m.parts.items()}
        detail = {}
        if key in custom:
            if custom[key] is old_quay:
                old_quay.HANDLERS[key](m, rows[key])
            else:
                custom[key].build(m, key)
            detail["builder"] = custom[key].__name__
        elif (
            i not in (218, 239, 171, 198, 167)
            and e.get("scope") != "context"
            and e.get("features")
            and not e.get("retain")
        ):
            wall = choose(scene, rows[key], e)
            if wall:
                detail = elevation(m, e, wall)
                if i in (20, 34, 184):
                    old_quay.extra(m, i, wall)
        if m.angles != [0]:
            raise ValueError(key)
        if not detail:
            continue
        added = [
            v
            for role, parts in m.parts.items()
            for v, _ in parts[before.get(role, 0) :]
        ]
        if not added:
            raise ValueError(key)
        mesh[key] = dict(
            detail,
            replaced=key in replace,
            start=len(triangles),
            end=len(triangles) + len(added),
        )
        triangles.extend(added)
    old_quay.square(m)
    x, y = old_quay.TREE
    (OUT / "square.json").write_text(
        json.dumps(
            {
                "obstacles": old_quay.blockers(),
                "tree": [x, y, old_quay.paving(x, y) - 0.05],
            }
        )
    )
    print("Records", len(register), "geometry", len(mesh), flush=True)
    np.save(OUT / "geometry.npy", np.array(triangles, "f"))
    (OUT / "geometry.json").write_text(json.dumps(mesh, indent=1))
    return m, replace


def main():
    scene, rows = prepare()
    m, replace = assemble(scene, rows)
    with flat_normals():
        files = list(retain(scene, [rows[k] for k in sorted(replace)]))
        files.extend(new_meshes(m, OUT, "SM_OT"))
    (OUT / "manifest.json").write_text(json.dumps(files, indent=1))


if __name__ == "__main__":
    main()
