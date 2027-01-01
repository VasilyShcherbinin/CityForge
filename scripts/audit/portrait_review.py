"""Verify the Phase 2 changes after reopening the map, then publish comparisons."""

import argparse
import json
import re
from pathlib import Path

from finish_review import PROJECT, digest, publish, read
from realm_review import captures

OUT = Path("runs/portrait")
BASE = "SurveyBenchmark04"
CONTENT = PROJECT / "Content/CityForge"


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def check(level):
    require(re.fullmatch("SurveyPortrait[A-Za-z0-9]+", level), level)
    before = OUT / BASE
    dest = OUT / level
    folder = CONTENT / level
    old = read(before / "surfaces.json")
    new = read(dest / "surfaces.json")
    edits = read(dest / "expected.json")
    require(old | edits == new, "Check reopened surfaces")
    for k in ("sky", "trees", "instances"):
        require(read(before / f"{k}.json") == read(dest / f"{k}.json"), k)
    require(
        digest(CONTENT / BASE / "ground.bin") == digest(folder / "ground.bin"),
        "Collision or elevation changed",
    )
    items = read(dest / "manifest.json")
    require(items == read(PROJECT / "Saved/Portrait/manifest.json"), "Stale export")
    cuts = {"paint": 24, "brick": 10, "glass": 12}
    labels = set()
    inventory = {"ground.bin", f"L_{level}.umap"}
    added = 0
    for item in items:
        role = item["role"]
        name = Path(item["file"]).stem
        label = item.get("replaces", name)
        inventory.add("Meshes/" + name + ".uasset")
        require(
            digest(PROJECT / "Saved/Portrait" / item["file"]) == item["sha256"], name
        )
        if "replaces" in item:
            require(
                label == "SM_CF_Centre_" + role and item["removed"] == cuts.pop(role),
                label,
            )
            require(
                digest(PROJECT / "Saved/Centre" / (label + ".fbx")) == item["source"],
                label,
            )
            require(old[label][2] == item["triangles"] + item["removed"], label)
            mat = old[label][1]
        elif role in ("room", "lamp", "pane"):
            inventory.add("Materials/M_P_" + role + ".uasset")
            mat = f"/Game/CityForge/{level}/Materials/M_P_{role}.M_P_{role}"
        else:
            mat = old["SM_CF_Centre_" + role][1]
        require(new[label] == [name, mat, item["triangles"]], label)
        if label not in old:
            added += item["triangles"]
        labels.add(label)
    require(
        not cuts and set(edits) == labels and len(new) == len(old) + 8,
        "Layer inventory",
    )
    files = [
        {"name": p.relative_to(folder).as_posix(), "sha256": digest(p)}
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    ]
    require(
        len(files) == 16 and inventory == {f["name"] for f in files},
        "Content inventory",
    )
    names = {p["name"]: p["label"] for p in read(OUT / "poses.json")}
    views = captures(OUT, BASE, level, count=10, scale=2)
    for key in ["commands", "hardware"]:
        require(
            read(before / "performance.json")[key]
            == read(dest / "performance.json")[key],
            key,
        )
    summary = {
        "level": level,
        "benchmark": names,
        "portrait": True,
        "views": views,
        "files": files,
        "added": added,
        "removed": 46,
    }
    publish(
        summary,
        OUT,
        [
            ("Phase 1", before / "performance.json"),
            ("Phase 2", dest / "performance.json"),
        ],
        tuple(names)[:5],
    )
    (dest / "verified.json").write_text(json.dumps(summary, indent=2))
    print(
        level,
        len(files),
        "files",
        len(views),
        "pairs",
        added,
        "triangles added, 46 retired",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("level")
    check(parser.parse_args().level)
