"""Verify district additions against the reopened October parent."""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import shapely as sh
from finish_review import PROJECT, digest, publish, read
from realm_review import captures

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unreal"))
from area_views import AREAS, BASE, OUT, area
from drive_ground import SHAPE, SOLID, stamp

CONTENT = PROJECT / "Content/CityForge"
CAMERAS = (
    "Terminus",
    "High",
    "AboveBar",
    "Station",
    "Albert",
    "StMary",
    "Victoria",
    "Peartree",
    "Aerial",
)


def require(ok, why):
    if not ok:
        raise ValueError(why)


def district_counts():
    counts = {key: Counter() for key in AREAS}
    for name, kind, _, _, x, y, _ in read(OUT / "placements.json"):
        require(name == area(x, y) and name != "Marina", name)
        counts[name][kind if kind in ("Tree", "Person") else "furniture"] += 1
    for k, points in [
        ("kerbs", read(OUT / "kerbs.json")),
        ("grilles", read(OUT / "pits.json")),
        (
            "plants",
            [p[:2] for group in read(OUT / "plants.json").values() for p in group],
        ),
        ("leaves", np.load(OUT / "leaves.npz")["centres"]),
    ]:
        for p in points:
            counts[area(*p)][k] += 1
    result = {}
    for key, c in counts.items():
        if key != "Marina":
            require(
                all(
                    c[x] > 0
                    for x in (
                        "Tree",
                        "Person",
                        "furniture",
                        "kerbs",
                        "grilles",
                        "plants",
                        "leaves",
                    )
                ),
                key,
            )
        result[key] = {"title": AREAS[key], **c}
        print(key, dict(c))
    result["City"] = {"title": "Southampton overview"}
    return result


def grid(folder):
    parent = (CONTENT / BASE / "ground.bin").read_bytes()
    size = int(np.prod(SHAPE))
    cells = np.frombuffer(parent, "u1", count=size).reshape(SHAPE).copy()
    original = cells.copy()
    for *_, x, y, r in read(OUT / "placements.json"):
        stamp(cells, sh.Point(x, y).buffer(r), SOLID)
    require(
        not np.any((cells != original) & (original != 0)),
        "Existing street, obstacle or parking changed",
    )
    require(
        cells.tobytes() + parent[size:] == (folder / "ground.bin").read_bytes(),
        "Ground mismatch",
    )
    for poses in read(OUT / "plants.json").values():
        x, y = ((np.array(poses)[:, :2] - [-2240, 1600]) * [2, -2]).astype(int).T
        require(not cells[y, x].any(), "Plant in occupied cell")
    return int(np.sum(original != cells))


def verify(level):
    require(re.fullmatch("SurveyAreas[A-Za-z0-9]+", level), level)
    folder = CONTENT / level
    dest = OUT / level
    before = OUT / BASE
    expected = read(dest / "expected.json")
    require(read(before / "sky.json") == read(dest / "sky.json"), "Daylight changed")
    old = read(before / "surfaces.json")
    new = read(dest / "surfaces.json")
    require(new == old | expected["meshes"], "District surface inventory")
    src = PROJECT / "Saved/Areas"
    windows = read(src / "Windows/manifest.json")["files"]
    additions = read(src / "Street/manifest.json")
    require(len(windows) == 4 and len(additions) == 9, "Export incomplete")
    wanted = {"ground.bin", f"L_{level}.umap"}
    for item in windows + additions:
        name = Path(item["file"]).stem
        actor = item.get("actor", name)
        group = "Windows" if "actor" in item else "Street"
        require(item["sha256"] == digest(src / group / item["file"]), name)
        require(new[actor][0] == name and new[actor][2] == item["triangles"], actor)
        if group == "Windows":
            require(
                old[actor][0] == item["replaces"]
                and new[actor][1].endswith(".M_F_glass"),
                actor,
            )
        wanted.add("Meshes/" + name + ".uasset")
    glass = {r["actor"] for r in windows}
    for name, v in old.items():
        require(new[name][2] == v[2] and (name in glass or new[name][0] == v[0]), name)
        if name.startswith("CF_Marina_"):
            require(new[name] == v, name)
    revised = [k for k in old if old[k] != new[k]]
    require(
        len(revised) == 30
        and all(
            new[k][1].startswith(
                (
                    "/Game/CityForge/SurveyFinish03/Materials/",
                    "/Game/CityForge/SurveyRealm03/Materials/",
                )
            )
            for k in revised
        ),
        "Facade and paving assignments",
    )
    require(len(new) == len(old) + len(additions), "Added meshes")
    inst = read(dest / "instances.json")
    prev = read(before / "instances.json")
    require(
        inst == prev | expected["instances"] and inst.keys() == prev.keys(),
        "Instance batches",
    )
    additions_by_group = read(OUT / "layout.json") | read(OUT / "plants.json")
    require(
        additions_by_group.keys() <= {k.split("_")[2] for k in prev},
        "Missing instance type",
    )
    for k, (n, mesh, mat) in prev.items():
        group = k.split("_")[2]
        require(inst[k] == [n + len(additions_by_group.get(group, [])), mesh, mat], k)
    trees = read(dest / "trees.json")
    prior = read(before / "trees.json")
    for key, old_poses in prior.items():
        poses = trees[key]
        require(poses[: len(old_poses)] == old_poses, key)
        rows = np.array(additions_by_group[key.split("_")[2]])
        require(
            np.allclose(
                poses[len(old_poses) :],
                rows[:, [0, 1, 2, 6, 6, 7]],
                atol=0.0003,
                rtol=0,
            ),
            key,
        )
    files = [
        {"name": p.relative_to(folder).as_posix(), "sha256": digest(p)}
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    ]
    require({i["name"] for i in files} == wanted, "Package mismatch")
    views = captures(OUT, BASE, level, count=38)
    for v, p in zip(views, read(OUT / "poses.json"), strict=True):
        v["area"] = p["area"] if p["name"] != "Aerial" else "City"
    summary = {
        "level": level,
        "views": views,
        "files": files,
        "districts": district_counts(),
        "gridCells": grid(folder),
        "panels": sum(v["panels"] for v in windows),
    }
    (dest / "verified.json").write_text(json.dumps(summary, indent=2))
    print(
        level,
        len(views),
        "pairs",
        len(files),
        "packages",
        summary["gridCells"],
        "cells",
        summary["panels"],
        "panes",
    )
    return summary


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("level")
    p.add_argument("--check-only", action="store_true")
    args = p.parse_args()
    report = verify(args.level)
    if not args.check_only:
        publish(
            report,
            OUT,
            [
                ("October", OUT / BASE / "performance.json"),
                ("Districts", OUT / args.level / "performance.json"),
            ],
            CAMERAS,
        )
