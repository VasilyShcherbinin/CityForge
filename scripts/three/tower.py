"""Build the full SurveyTower02 inventory from its recorded meshes and source FBX files."""

import argparse
import gzip
import hashlib
import json
import subprocess

import numpy as np
from grove import (
    ROOT,
    RUNS,
    SAVED,
    distant_leaves,
    geometry,
    placements,
    project,
    read,
    scans,
)
from PIL import Image
from scipy.spatial import cKDTree

LEVEL = "SurveyTower02"
BASE = RUNS / "tower" / LEVEL
OUT = RUNS / "three" / LEVEL
BOUNDS = (-2240, -460, 1200, 1600)
# Importer discarded these degenerate faces. Keep the exact staged geometry.
IMPORT_LOSS = {
    "CF_Outer_asphalt_00": 4,
    "CF_Outer_grass_00": 1,
    "SM_CF_Retained_CF_Outer_plain_01": 1,
    "SM_CF_Retained_CF_Outer_plain_02": 3,
    "SM_CF_Retained_CF_Outer_stone_00": 1,
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def layout():
    groups = placements((-5000, -5000, 5000, 5000))
    # Three trees in the earlier layout are absent from the final map. Match
    # the surveyed instance centres, keeping yaw from their source transforms.
    trees = read(BASE / "trees.json")
    for key, rows in groups.items():
        if not key.startswith("Tree"):
            continue
        name = f"SM_CF_{key}_bark" + ("" if "G" in key else "_0")
        expected = np.array(trees[name])
        if not np.array_equal(expected, trees[name.replace("bark", "foliage")]):
            raise ValueError(name)
        distance, idx = cKDTree([r[:2] for r in rows]).query(expected[:, :2])
        if max(distance) > 0.001 or len(set(idx)) != len(idx):
            raise ValueError(f"Tree positions changed for {name}")
        groups[key] = [rows[i] for i in idx]
        actual = [[*r[:3], r[6], r[6], r[7]] for r in groups[key]]
        np.testing.assert_allclose(actual, expected, atol=0.001, rtol=0)
    return groups


def inventory(groups):
    sources = {}
    for stage in [
        "../Data",
        "StreetInputs",
        "Urban",
        "Parking",
        "Frontages",
        "SurveyBase",
        "Survey",
        "Realm",
        "Tide",
        "Autumn/Litter",
        "Areas/Street",
        "Centre",
        "Benchmark",
        "Portrait",
        "Grove",
        "Tower",
        "Precinct",
        "Fronts",
        "SurveyVillageBase",
        "SurveyVillage",
        "Quay",
        "Union",
        "Empress",
        "Finish",
        "Areas/Windows",
        "EmpressBase",
        "QuayBase",
    ]:
        folder = SAVED / stage
        indices = ["street" if stage == "StreetInputs" else "manifest"]
        if stage in ("Fronts", "Centre"):
            indices.append("replaced")
        for index in indices:
            doc = read(folder / (index + ".json"))
            if stage in ("Tower", "Precinct"):
                level = BASE if stage == "Tower" else RUNS / "precinct/SurveyPrecinct03"
                if doc != read(level / "manifest.json"):
                    raise ValueError(f"{stage} staging differs from verified build")
            for item in doc["files"] if isinstance(doc, dict) else doc:
                path = folder / item["file"]
                if path.stem in sources:
                    raise ValueError(f"Ambiguous source {path}")
                sources[path.stem] = path, item

    for label, (name, mat, n) in read(BASE / "surfaces.json").items():
        path, item = sources[name]
        if item["triangles"] - IMPORT_LOSS.get(name, 0) != n:
            raise ValueError(label)
        if mat.endswith(".M_CF_glass"):
            item = {**item, "role": "window"}  # Original marina glass has UV0 only.
        elif mat.endswith("_slate"):
            item = {**item, "role": "slate"}
        yield path, item, None
    for label, (count, name, mat) in read(BASE / "instances.json").items():
        path, item = sources[name]
        group = item.get("group", label.split("_")[2])
        if len(groups[group]) != count:
            raise ValueError((label, count, len(groups[group])))
        yield path, item, group


def cameras():
    poses = []
    for folder, level, prefix in [
        ("tower", LEVEL, ""),
        ("precinct", "SurveyPrecinct03", "W"),
        ("grove", "SurveyGrove04", "G"),
    ]:
        root = RUNS / folder
        check = read(root / level / "verified.json")
        if check["level"] != level or (
            "poses" in check and digest(root / "poses.json") != check["poses"]
        ):
            raise ValueError(level)
        by_name = {v["name"]: v for v in check["views"]}
        for pose in read(root / "poses.json"):
            name = pose["name"]
            view = by_name[name]
            source = root / view["after"]
            if digest(source) != view["after_hash"]:
                raise ValueError(source)
            pose["name"] = prefix + name[1:] if prefix else name
            pose["label"] = pose.get("label", name)
            pose["source"] = level
            pose["hash"] = view["after_hash"]
            with Image.open(source) as im:
                w, h = pose["size"]
                if im.size != (w * 2, h * 2):
                    raise ValueError(source)
                im.convert("RGB").resize((w, h), Image.Resampling.LANCZOS).save(
                    OUT / (pose["name"] + ".jpg"), quality=95, subsampling=0
                )
            poses.append(pose)
    for label, eye, target in [
        ("Marina", [245, -180, 163], [0, 0, 4]),
        ("Hotel", [-22, -112, 23], [-102, -37, 14]),
        ("Stadium", [134, 993, 220], [-38, 1150, 22]),
        ("Itchen", [570, -94, 137], [405, 385, 14]),
        ("City", [-546, -1110, 1940], [-520, 590, 0]),
    ]:
        poses.append(
            {
                "name": label,
                "label": label,
                "eye": eye,
                "target": target,
                "fov": 68,
                "size": [1600, 1000],
            }
        )
    return poses


def pack(stream, buffers):
    # Weld only byte-identical corners. Retain UV breaks and colour boundaries.
    arrays = [a.reshape(-1, a.shape[2]) for a in buffers.values()]
    count = len(arrays[0])
    attrs = {}
    if count > 300:
        data = np.concatenate(
            [np.ascontiguousarray(a).view("u1") for a in arrays], axis=1
        )
        _, idx, inv = np.unique(
            data.view(f"V{data.shape[1]}").ravel(),
            return_index=True,
            return_inverse=True,
        )
        if len(idx) < 0.78 * count:
            stream.write(bytes(-stream.tell() % 4))
            dtype = "<u2" if len(idx) < 65536 else "<u4"
            attrs["index"] = [stream.tell(), np.dtype(dtype).itemsize]
            stream.write(inv.astype(dtype).tobytes())
            arrays = [a[idx] for a in arrays]
    for key, a in zip(buffers, arrays, strict=True):
        stream.write(bytes(-stream.tell() % 4))
        attrs[key] = [stream.tell(), a.shape[1]]
        stream.write(a.tobytes())
    return {"attrs": attrs, "count": count, "vertices": len(arrays[0])}


def split(buffers):
    # Keep contiguous spatial batches small enough for frustum culling.
    pos = buffers["position"]
    if len(pos) < 12000 or max(np.ptp(pos.reshape(-1, 3), axis=0)) < 350:
        yield buffers
        return
    x, _, z = np.floor(pos.mean(axis=1).T / 320).astype(int)
    key = x + z * 64
    order = np.argsort(key, kind="stable")
    for batch in np.split(order, np.flatnonzero(np.diff(key[order])) + 1):
        yield {k: a[batch] for k, a in buffers.items()}


def build():
    groups = layout()
    meshes = []
    hashes = {}
    static = instances = triangles = 0
    with gzip.GzipFile(OUT / "scene.bin.gz", "wb", compresslevel=2, mtime=0) as stream:
        for path, item, group in inventory(groups):
            buffers = geometry(path, item, bool(group), bounds=None)
            hashes[path.stem] = item["sha256"]
            role = item["role"]
            if path.stem in {"SM_T_stone", "SM_W_stone", "SM_T_plain"}:
                p = buffers["position"][:, :, [0, 2, 1]].astype(float)
                p[:, :, 1] *= -1
                buffers["uv"] = project(p, 2.0).astype("<f4")
                role = "limestone" if item["role"] == "stone" else "clock"
            if path.stem == "SM_T_paint":
                role = "bronze"
            if group:
                instances += 1
            else:
                static += 1
                triangles += len(buffers["position"])
            levels = {"all": buffers}
            if role == "foliage":
                levels = {
                    "near": buffers,
                    "far": distant_leaves(buffers, "form" in item),
                }
            for level, channels in levels.items():
                for batch in split(channels):
                    meshes.append(
                        {
                            "name": path.stem,
                            "group": group,
                            "role": role,
                            "level": level,
                            **pack(stream, batch),
                        }
                    )
            if (static + instances) % 40 == 0:
                print(static + instances, "source meshes packed", flush=True)
    if (static, instances, triangles) != (155, 76, 9208782):
        raise ValueError((static, instances, triangles))
    scene = {
        "level": LEVEL,
        "meshes": meshes,
        "layout": groups,
        "bounds": BOUNDS,
        "poses": cameras(),
    }
    (OUT / "scene.json").write_text(json.dumps(scene, separators=(",", ":")))
    report = {
        "level": LEVEL,
        "static": static,
        "instance_groups": instances,
        "placements": sum(map(len, groups.values())),
        "static_triangles": triangles,
        "import_loss": IMPORT_LOSS,
        "sources": hashes,
        "geometry": digest(OUT / "scene.bin.gz"),
    }
    (OUT / "conversion.json").write_text(json.dumps(report, indent=2))
    print(len(meshes), "batches", triangles, "static triangles")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    build()
    scans(args.offline, OUT, BOUNDS)
    subprocess.run(["node", "demo/grove/bundle.mjs", "--tower"], cwd=ROOT, check=True)
