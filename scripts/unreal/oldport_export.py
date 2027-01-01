"""Select exact v2 triangle multisets in the live Old Town parent, preserving all other corners."""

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
OUT = ROOT / "Saved/OldPort"
RUN = Path("runs/oldport")
BASE = Path("runs/oldtown/SurveyOldTown05")
STUDY = Path("studies/old-port")
# OldPort removed this mistaken Bowling Green House overlay without
# generating any replacement triangles. It has no OldPort geometry span.
REMOVED_FRONT = "way/183690159"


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


def applied_details(scene, rows):
    """Replay the seeded trim for the original IDs and exact plant slab spans."""
    from frontages import detail

    saved=ROOT/"Saved"
    trim=read(saved/"Frontages/manifest.json")["buildings"]
    panels={role:scene.geometry["District_"+role].triangles for role in ("Glass","Joinery","Stonework")}
    keys={r["id"] for r in rows}
    parts={}
    for r in rows:
        key=r["id"]
        if key not in trim:
            continue
        pieces=list(detail(r,panels))
        if Counter(kind for kind,_ in pieces)!=Counter(trim[key]):
            raise ValueError(("Trim changed",key))
        parts[key+" trim"]=np.concatenate([v for _,(v,_) in pieces])*100
    with np.load(saved/"Urban/relief.npz") as data:
        relief=data["tri"]
    start=0
    for key,blocks in read(saved/"Urban/relief.json").items():
        end=start+30*len(blocks)
        if key in keys:
            xyz=relief[start:end]
            for slab,tri in zip(blocks,xyz.reshape(-1,30,3,3),strict=True):
                if not np.allclose(tri[:2,:,:2].mean(axis=(0,1)),np.mean(slab["xy"],axis=0),rtol=0,atol=.002):
                    raise ValueError(("Slab mismatch",key))
            parts[key+" relief"]=xyz*100
        start=end
    if start!=len(relief):
        raise ValueError("Plant slab inventory")
    return parts


def retain(
    scene,
    rows,
    *,
    parent=BASE,
    saved=OUT,
    prefix="SM_OP",
    extra=(),
    retire=(),
    previous=None,
    remove_details=False,
    revise_retained=None,
):
    sources = {}
    for directory, index in [
        ("Data", "manifest"),
        ("Saved/SurveyBase", "manifest"),
        ("Saved/PhotoMirror", "replaced"),
        ("Saved/Centre", "replaced"),
        ("Saved/Tower", "manifest"),
        ("Saved/Parade", "manifest"),
        ("Saved/OldTown", "manifest"),
        *([("Saved/Fronts", "replaced")] if remove_details else []),
        *extra,
    ]:
        folder = ROOT / directory
        files = read(folder / (index + ".json"))
        for item in files if isinstance(files, list) else files["files"]:
            path = folder / item["file"]
            sources[path.stem] = path, item
    parts = {r["id"]: np.concatenate(list(original(scene, r))) * 100 for r in rows}
    # Ocean Quay and the east garage in CityPass. Revised ranges leave
    # four obsolete skirts. Their exposed vertical faces cut
    # across the loading yard and a garage threshold. Match them with the same exact winding,
    # coordinates and multiplicity as the walls above, only for this study.
    if prefix == "SM_CP":
        skirts = {
            "way/761831769": (143184, 143196),
            "way/289405988": (140430, 140458),
            "way/289406006": (140558, 140610),
            "way/289405951": (140102, 140122),
        }
        for r in rows:
            key = r["id"]
            if key not in skirts:
                continue
            i, j = skirts[key]
            if tuple(r["faces"]["Foundations"]) != (i, j):
                raise ValueError(("Unexpected foundation", key))
            mesh = scene.geometry["Foundations"]
            tri = mesh.vertices[mesh.faces[i:j]][:, :, [0, 2, 1]].astype("f")
            tri[:, :, 1] *= -1
            parts[key] = np.concatenate((parts[key], tri * 100))
    if remove_details:
        details=applied_details(scene,rows)
        (saved/"retired-details.json").write_text(json.dumps({k:len(v) for k,v in details.items()},indent=1))
        parts.update(details)
    # Retire exact previous overlays when replacing a body or reskinning it.
    prev = read(BASE / "geometry.json")
    overlay = np.load(BASE / "geometry.npy")
    # For a later replacement of a reskinned v2 body, the initial OldTown
    # facade is already gone. Only remove the currently live overlay.
    revised_keys = set().union(
        *(
            keys
            for folder, keys in (previous or {}).items()
            if folder != ROOT / "Saved/Survey"
        )
    )
    if RUN / "SurveyOldPort03" in (previous or {}):
        revised_keys.add(REMOVED_FRONT)
    for key in set(parts).union(retire) - revised_keys:
        if key in prev:
            r = prev[key]
            if r["replaced"]:
                raise ValueError("Expected a retained v2 body")
            parts[key + " front"] = overlay[r["start"] : r["end"]] * 100
    if previous:
        # Replacement bodies in later revisions have no v2 shell left.
        # Their per-ID ENU spans are the exact source of the current FBX batches.
        for folder, keys in previous.items():
            if keys and folder == ROOT / "Saved/Survey":
                with np.load(folder / "sites.npz") as archive:
                    for key in keys:
                        parts[key + " survey"] = archive[key] * 100
            elif keys:
                index = read(folder / "geometry.json")
                xyz = np.load(folder / "geometry.npy")
                for key in keys:
                    r = index[key]
                    parts[key + " revised"] = xyz[r["start"] : r["end"]] * 100
    v = np.concatenate(list(parts.values()))
    target = face_keys(v)
    hits = Counter()
    retired = {}
    for actor, (name, material, count) in read(parent / "surfaces.json").items():
        revised = (
            ("SM_OM_", "SM_OT_", "SM_OW_", "SM_OCX_", "SM_OP_", "SM_CF_Survey_")
            if previous
            else ("SM_OT_",)
        )
        if remove_details:
            # The v2 marina partition reaches Bernard Street. Its retained
            # material batches also contain ordinary, unreviewed buildings.
            # Apply the same exact multiset check on both sides of the seam.
            revised += ("SM_CF_Trim_", "SM_CF_Relief_", "CF_Marina_")
        if not actor.startswith(revised) and not any(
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
        if remove_details and mask.all():
            # A whole batch may belong to the replacement set. Record it
            # only after checking both counts and the global face multiset.
            if len(found) != len(xyz) or len(xyz) != count:
                raise ValueError(("Unexpected complete batch", actor, len(xyz), count))
            retired[actor] = [name, material, count]
            continue
        dest = saved / (prefix + "_" + actor + ".fbx")
        # Apply location-specific height repairs only after matching the
        # original triangle multiset, before the checked UV and colour transfer.
        if revise_retained is not None:
            xyz = revise_retained(actor, xyz, mask)
        rec = retain_faces(dest, actor, path, item, raw, xyz, mask)
        yield dict(rec, parent_count=count)
    if hits != target:
        raise ValueError(
            (
                "Incomplete removal",
                {
                    k: missing
                    for k, block in parts.items()
                    if (missing := sum(
                        max(0, count - hits[t]) for t, count in face_keys(block).items()
                    ))
                },
                sum((hits - target).values()),
            )
        )
    if remove_details:
        (saved / "retired.json").write_text(json.dumps(retired, indent=2))


def prepare(saved=OUT):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    saved.mkdir(parents=True, exist_ok=True)
    if (
        export.digest(GLB / "model.glb") != MODEL
        or export.digest(GLB / "report.json") != REPORT
    ):
        raise ValueError("v2 release required")
    return trimesh.load_scene(GLB / "model.glb", process=False), {
        r["id"]: r for r in read(GLB / "report.json")["extension"]
    }


def assemble(modules, *, run=RUN, saved=OUT, remove=None):
    ids = read(run / "baseline.json")["ids"]
    m = Geometry()
    spans = {}
    obstacles = []
    triangles = []
    for module in modules:
        if not module.REPLACE <= module.KEYS <= set(ids) or spans.keys() & module.KEYS:
            raise ValueError(module)
        for key in sorted(module.KEYS):
            start = {k: len(v) for k, v in m.parts.items()}
            module.build(m, key)
            if m.angles != [0]:
                raise ValueError(key)
            first = len(triangles)
            for role, parts in m.parts.items():
                i = start.get(role, 0)
                if i == len(parts):
                    continue
                # Do not send degenerate survey clipping slivers to the FBX importer.
                xyz = np.array([v for v, _ in parts[i:]], dtype="f")
                u, v, w = xyz.transpose(1, 0, 2)
                keep = np.linalg.norm(np.cross(v - u, w - u), axis=1) > 0.00001
                # FBX stores centimetres. A valid metre-space face can lose
                # an edge after the float32 conversion in export.export_piece.
                # Fail with the building ID before starting Unreal.
                if run.name == "citypass":
                    from citypass_precision import check_faces

                    check_faces(xyz[keep], key, role)
                if not keep.all():
                    parts[i:] = [q for q, ok in zip(parts[i:], keep, strict=True) if ok]
                triangles.extend(xyz[keep])
            if first == len(triangles):
                raise ValueError(key)
            spans[key] = {
                "builder": module.__name__,
                "replaced": key in module.REPLACE,
                "start": first,
                "end": len(triangles),
            }
        if hasattr(module, "blockers"):
            obstacles.extend(module.blockers())
    np.save(saved / "geometry.npy", np.asarray(triangles, dtype="f"))
    (saved / "geometry.json").write_text(json.dumps(spans, indent=1))
    (saved / "site.json").write_text(
        json.dumps({"obstacles": obstacles, "remove": remove or {}}, indent=1)
    )
    return m, [k for k, r in spans.items() if r["replaced"]]


def clear_deck():
    # Photograph of the unenclosed pier apron shows lights and rails, no rows of street trees.
    import port_pier as pier

    trees = read(BASE / "trees.json")
    cut = {}
    for group in range(4):
        a, b = [f"SM_CF_Tree{group}_{part}_0" for part in ("bark", "foliage")]
        if trees[a] != trees[b]:
            raise ValueError("Mismatched trees")
        coords = []
        for rec in trees[a]:
            t, s = (np.array(rec[:2]) - pier.A) @ pier.R.T
            if -22 < t < 26 and -135 < s < 86:
                coords.append(rec)
        cut[a] = cut[b] = coords
    return cut


def main():
    import port_canal
    import port_harbour
    import port_pier
    import port_winkle

    scene, rows = prepare()
    m, replace = assemble(
        [port_pier, port_harbour, port_winkle, port_canal], remove=clear_deck()
    )
    with flat_normals():
        # Only the previous misidentified Bowling Green House overlay at Lower Canal Walk.
        files = list(
            retain(scene, [rows[k] for k in replace], retire=[REMOVED_FRONT])
        )
        files.extend(new_meshes(m, OUT, "SM_OP"))
    (OUT / "manifest.json").write_text(json.dumps(files, indent=1))


if __name__ == "__main__":
    main()
