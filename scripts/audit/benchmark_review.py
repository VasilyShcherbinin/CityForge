"""Check the reopened Above Bar map and publish the five comparison pairs."""

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import shapely as sh
from finish_review import PROJECT, digest, publish, read
from realm_review import captures

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unreal"))
from drive_ground import SHAPE, SOLID, stamp

OUT = Path("runs/benchmark")
BASE = "SurveyCentre10"
CONTENT = PROJECT / "Content/CityForge"
INPUT = PROJECT / "Saved/Benchmark"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def check(level):
    require(re.fullmatch("SurveyBenchmark[A-Za-z0-9]+", level), level)
    before = OUT / BASE
    dest = OUT / level
    folder = CONTENT / level
    expected = read(dest / "expected.json")
    old = read(before / "surfaces.json")
    new = read(dest / "surfaces.json")
    require(old | expected["meshes"] == new, "Surface mismatch")
    require(read(dest / "sky.json") == expected["sky"], "Sky did not persist")
    roles = {
        "M_F_glass": "glass",
        "M_F_brick": "brick",
        "M_F_buff": "brick",
        "M_F_ashlar": "stone",
        "M_R_paving": "paving",
    }
    for key, (mesh, mat, count) in old.items():
        role = roles.get(mat.split(".")[-1])
        if role:
            name = "M_B_" + role
            mat = f"/Game/CityForge/{level}/Materials/{name}.{name}"
        require(new[key] == [mesh, mat, count], key)
    items = read(INPUT / "manifest.json")["files"]
    extra = {
        Path(i["file"]).stem: i for i in items if i["role"] not in ("foliage", "cloth")
    }
    require(set(new) - set(old) == set(extra) and len(extra) == 3, "Street meshes")
    for key, item in extra.items():
        role = item["role"]
        material = "M_A_roadpaint" if role == "roadpaint" else "M_F_" + role
        require(
            new[key][0] == key
            and new[key][2] == item["triangles"]
            and new[key][1].endswith("." + material),
            key,
        )
    old_i = read(before / "instances.json")
    new_i = read(dest / "instances.json")
    require(old_i | expected["instances"] == new_i, "Instance mismatch")
    require(len(expected["instances"]) == 5, "Canopy and pedestrian variants")
    for key, entry in old_i.items():
        if (
            key.startswith("SM_CF_Tree") and "_foliage_" in key
        ) or key == "SM_CF_Person3_cloth_0":
            require(
                new_i[key][0] == entry[0]
                and new_i[key][1] == "SM_CF_Benchmark_" + key.split("_")[2]
                and new_i[key][2]
                == (
                    entry[2]
                    if "_cloth_" in key
                    else f"/Game/CityForge/{level}/Materials/M_B_canopy.M_B_canopy"
                ),
                key,
            )
        else:
            require(new_i[key] == entry, key)
    require(
        read(before / "trees.json") == read(dest / "trees.json"),
        "Tree placements changed",
    )
    raw = (CONTENT / BASE / "ground.bin").read_bytes()
    cells = np.frombuffer(raw, dtype="u1", count=int(np.prod(SHAPE))).reshape(SHAPE)
    proposed = cells.copy()
    obstacles = read(INPUT / "obstacles.json")
    for poly in obstacles:
        stamp(proposed, sh.from_geojson(poly), SOLID)
    mask = proposed != cells
    require(mask.any() and not cells[mask].any(), "Road or parking changed")
    require(
        (folder / "ground.bin").read_bytes() == proposed.tobytes() + raw[cells.size :],
        "Collision or elevation",
    )
    files = [
        {"name": p.relative_to(folder).as_posix(), "sha256": digest(p)}
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    ]
    inventory = {"ground.bin", f"L_{level}.umap"}
    inventory.update(f"Meshes/{Path(i['file']).stem}.uasset" for i in items)
    inventory.update(
        f"Materials/M_B_{role}.uasset" for role in {*roles.values(), "canopy"}
    )
    inventory.update(
        f"Textures/T_B_{key}_{channel}.uasset"
        for key in ("Brick", "Stone", "Paving")
        for channel in ("Color", "Packed")
    )
    require(
        len(files) == 21 and {i["name"] for i in files} == inventory, "Level inventory"
    )
    names = {p["name"]: p["label"] for p in read(OUT / "poses.json")}
    views = captures(OUT, BASE, level, count=5, scale=2)
    summary = {
        "level": level,
        "benchmark": names,
        "views": views,
        "files": files,
        "props": len(obstacles),
        "solid_cells": int(mask.sum()),
    }
    require(
        read(before / "performance.json")["commands"]
        == read(dest / "performance.json")["commands"],
        "Capture settings",
    )
    require(
        "t.MaxFPS 72" in read(dest / "performance.json")["commands"],
        "Check profile frame cap",
    )
    publish(
        summary,
        OUT,
        [
            ("Original", before / "performance.json"),
            ("Benchmark", dest / "performance.json"),
        ],
        tuple(names),
    )
    (dest / "verified.json").write_text(json.dumps(summary, indent=2))
    print(
        len(old),
        "original meshes,",
        len(new_i),
        "instance groups,",
        len(files),
        "files,",
        len(views),
        "camera pairs,",
        int(mask.sum()),
        "collision cells",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("level")
    check(parser.parse_args().level)
