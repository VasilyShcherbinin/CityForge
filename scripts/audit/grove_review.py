"""Check the reopened planting study against the original inventory and driver grid."""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from finish_review import PROJECT, digest, publish, read
from portrait_review import require
from realm_review import captures

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unreal"))
import grove_ground
import grove_square

OUT = Path("runs/grove")
BASE = "SurveyPortrait02"
CONTENT = PROJECT / "Content/CityForge"
STAGING = PROJECT / "Saved/Grove"


def placements(rows):
    return Counter(tuple(round(x, 4) for x in t) for t in rows)


def check_instances(before, dest, sites, level):
    instances = read(before / "instances.json")
    trees = read(before / "trees.json")
    moved = 0
    park = {role: [[], []] for role in ("bark", "foliage")}
    for i in range(6):
        extra = [[x, y, z, s, s, v] for idx, x, y, z, _, s, v in sites if idx == i]
        for role in ["bark", "foliage"]:
            label = f"SM_CF_Tree{i}_{role}_0"
            new = f"SM_CF_TreeG{i}_{role}"
            if i < 4:
                outside = []
                inside = []
                for t in trees[label]:
                    x, y = t[:2]
                    if -978 < x < -890 and 1290 < y < 1460:
                        park[role][i % 2].append(t)
                    elif -1105 <= x <= -890 and 1090 <= y <= 1560:
                        inside.append(t)
                    else:
                        outside.append(t)
                trees[label] = outside
                instances[label][0] = len(outside)
            else:
                inside = park[role][i - 4]
            if role == "bark":
                moved += len(inside)
            trees[new] = inside + extra
            instances[new] = [
                len(trees[new]),
                new,
                f"/Game/CityForge/{level}/Materials/M_G_{role}.M_G_{role}",
            ]
    require(instances == read(dest / "instances.json"), "Instance counts or materials")
    reopened = read(dest / "trees.json")
    require(reopened.keys() == trees.keys() and moved == 179, "Tree groups")
    for label, rows in trees.items():
        require(placements(rows) == placements(reopened[label]), label)
    return moved


def check(level):
    require(re.fullmatch("SurveyGrove[A-Za-z0-9]+", level), level)
    before = OUT / BASE
    dest = OUT / level
    folder = CONTENT / level
    sites = read(dest / "sites.json")
    require(
        sites == [list(row) for row in grove_square.build()], "Unexpected square layout"
    )
    replaced = check_instances(before, dest, sites, level)
    require(read(before / "sky.json") == read(dest / "sky.json"), "Sky changed")
    parent = (CONTENT / BASE / "ground.bin").read_bytes()
    require(
        grove_ground.updated(parent, sites) == (folder / "ground.bin").read_bytes(),
        "Drive grid",
    )
    new = read(dest / "surfaces.json")
    old = read(before / "surfaces.json")
    edits = read(dest / "expected.json")
    require(old | edits == new and len(new) == len(old) + 3, "Static mesh inventory")
    inventory = {"ground.bin", f"L_{level}.umap"}
    for role in ["bark", "foliage", "litter"]:
        inventory.add(f"Materials/M_G_{role}.uasset")
    textures = {}
    for channel in ["Color", "Packed"]:
        path = STAGING / "Textures" / f"T_G_Bark_{channel}.png"
        textures[path.name] = digest(path)
        inventory.add(f"Textures/T_G_Bark_{channel}.uasset")
    items = read(dest / "manifest.json")
    require(items == read(STAGING / "manifest.json"), "Stale mesh export")
    for item in items:
        label = Path(item["file"]).stem
        role = item["role"]
        inventory.add(f"Meshes/{label}.uasset")
        require(digest(STAGING / item["file"]) == item["sha256"], label)
        if "form" in item:
            require(
                label == f"SM_CF_TreeG{item['form']}_{role}"
                and role in ("bark", "foliage"),
                label,
            )
        else:
            m = (
                f"{level}/Materials/M_G_litter.M_G_litter"
                if role == "litter"
                else f"SurveyFinish03/Materials/M_F_{role}.M_F_{role}"
            )
            require(
                edits[label] == [label, "/Game/CityForge/" + m, item["triangles"]],
                label,
            )
    files = [
        {"name": p.relative_to(folder).as_posix(), "sha256": digest(p)}
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    ]
    require(
        len(files) == 22 and inventory == {f["name"] for f in files},
        "Content inventory",
    )
    names = {p["name"]: p["label"] for p in read(OUT / "poses.json")}
    views = captures(OUT, BASE, level, count=12, scale=2)
    require(
        read(before / "performance.json")["commands"]
        == read(dest / "performance.json")["commands"],
        "Profile settings",
    )
    summary = {
        "level": level,
        "benchmark": names,
        "grove": True,
        "textures": textures,
        "views": views,
        "files": files,
        "replaced": replaced,
    }
    publish(
        summary,
        OUT,
        [
            ("Phase 2", before / "performance.json"),
            ("Phase 3", dest / "performance.json"),
        ],
        tuple(names)[:5] + ("B11", "B12"),
    )
    (dest / "verified.json").write_text(json.dumps(summary, indent=2))
    print(
        level,
        len(files),
        "files",
        len(views),
        "pairs",
        replaced,
        "trees rebuilt",
        len(sites),
        "planted",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("level")
    check(parser.parse_args().level)
