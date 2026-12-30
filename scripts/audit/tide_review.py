"""Verify the saved environment independently of the build process."""

import argparse
import json
import re
from pathlib import Path

import numpy as np
from finish_review import PROJECT, digest, publish, read
from realm_review import captures

OUT = Path("runs/tide")
BASE = "SurveyRealm03"
CONTENT = PROJECT / "Content/CityForge"


def check(level):
    if not re.fullmatch("SurveyTide[A-Za-z0-9]+", level):
        raise ValueError(level)
    dest = OUT / level
    expected = read(dest / "expected.json")
    sky = read(dest / "sky.json")
    if (
        sky != expected["sky"]
        or len(sky) != 5
        or not sky["DirectionalLight"]["cast_cloud_shadows"]
        or sky["ExponentialHeightFog"]["start_distance"] != 3400
    ):
        raise ValueError("Lighting mismatch")
    old = read(OUT / BASE / "surfaces.json")
    new = read(dest / "surfaces.json")
    if len(old) != 101 or old.keys() != new.keys() or old | expected["meshes"] != new:
        raise ValueError("Surface mismatch")
    if set(expected["meshes"]) != {"CF_Marina_water_00"} or any(
        new[k][::2] != v[::2] for k, v in old.items()
    ):
        raise ValueError("Original geometry changed")
    prev = read(OUT / BASE / "instances.json")
    inst = read(dest / "instances.json")
    if len(prev) != 61 or len(inst) != 64 or prev | expected["instances"] != inst:
        raise ValueError("Instance mismatch")
    for k, v in prev.items():
        if v[:2] != inst[k][:2] or (
            inst[k] != v
            and not (k.startswith("SM_CF_Tree") or k == "SM_R_Planter_leaves")
        ):
            raise ValueError(k)
    layout = read(OUT / "layout.json")
    if set(layout) != {"Tussock", "Shrub", "Border"}:
        raise ValueError(layout.keys())
    counts = {}
    for k, poses in layout.items():
        if not np.isfinite(poses).all() or len(poses) != inst[f"SM_T_{k}_leaves"][0]:
            raise ValueError(k)
        counts[k] = len(poses)
    folder = CONTENT / level
    wanted = {"L_" + level + ".umap", "ground.bin"}
    mask = read(OUT / "maps/manifest.json")
    for name, value in mask["sources"].items():
        if digest(PROJECT / "Data" / name) != value:
            raise ValueError(name)
    for source, kind, items in [
        (PROJECT / "Saved/Tide", "Meshes", read(PROJECT / "Saved/Tide/manifest.json")),
        (OUT / "maps", "Textures", mask["files"]),
    ]:
        for item in items:
            if digest(source / item["file"]) != item["sha256"]:
                raise ValueError(item["file"])
            wanted.add(kind + "/" + Path(item["file"]).stem + ".uasset")
    wanted.update(
        "Materials/M_T_" + role + ".uasset"
        for role in ("Estuary", "Foliage", "Bark", "Herbaceous")
    )
    files = [
        {"name": f.relative_to(folder).as_posix(), "sha256": digest(f)}
        for f in sorted(folder.rglob("*"))
        if f.is_file()
    ]
    if {i["name"] for i in files} != wanted:
        raise ValueError("Unexpected assets")
    if digest(folder / "ground.bin") != digest(CONTENT / BASE / "ground.bin"):
        raise ValueError("Collision grid or heights changed")
    views = captures(OUT, BASE, level)
    summary = {
        "level": level,
        "views": views,
        "plants": counts,
        "files": files,
        "sky": sky,
    }
    (dest / "verified.json").write_text(json.dumps(summary, indent=2))
    print(level, len(views), "pairs", len(files), "packages", counts)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("level")
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    report = check(args.level)
    if not args.check_only:
        publish(
            report,
            OUT,
            [
                ("Streets", OUT / BASE / "performance.json"),
                ("Waterfront", OUT / args.level / "performance.json"),
            ],
        )
