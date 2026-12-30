"""Check the reopened street study against the driving parent and publish offline."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np
from finish_review import PROJECT, digest, publish, read
from PIL import Image

OUT = Path("runs/realm")
BASE = "SurveyFinish03"
CONTENT = PROJECT / "Content/CityForge"


def captures(out, base, level, count=22, *, scale=1):
    views = []
    for cam in read(out / "poses.json"):
        v = {"name": cam["name"]}
        for key, rev in [("before", base), ("after", level)]:
            path = out / rev / (cam["name"] + ".png")
            with Image.open(path) as im:
                if (
                    im.size != tuple(scale * axis for axis in cam["size"])
                    or im.convert("L").getextrema()[1] < 65
                ):
                    raise ValueError(path)
            v[key] = path.relative_to(out).as_posix()
            v[key + "_hash"] = digest(path)
        if v["before_hash"] == v["after_hash"]:
            raise ValueError("Duplicate capture")
        views.append(v)
    if len(views) != count:
        raise ValueError("Camera count")
    return views


def check(level):
    if not re.fullmatch("SurveyRealm[A-Za-z0-9]+", level):
        raise ValueError(level)
    dest = OUT / level
    expected = read(dest / "expected.json")
    old = read(OUT / BASE / "surfaces.json")
    new = read(dest / "surfaces.json")
    if len(old) != 99 or len(new) != 101 or (old | expected["meshes"]) != new:
        raise ValueError("Missing surface")
    for key, value in old.items():
        if (
            key not in {"CF_Marina_ground_00", "CF_Marina_asphalt_00"}
            and new[key] != value
        ):
            raise ValueError(key)
        if value[::2] != new[key][::2]:
            raise ValueError("Source geometry changed")
    prev = read(OUT / BASE / "instances.json")
    inst = read(dest / "instances.json")
    layout = read(OUT / "layout.json")
    if expected["instances"] != inst or len(inst) != 61 or len(prev) != 49:
        raise ValueError("Instance persistence")
    groups = set()
    for name, values in inst.items():
        group = name.split("_")[2]
        groups.add(group)
        if name in prev and prev[name][1:] != values[1:]:
            raise ValueError(name)
        if values[0] != len(layout[group]) + prev.get(name, [0])[0]:
            raise ValueError(name)
    if set(layout) != groups:
        raise ValueError("Unplaced assets")
    totals = Counter()
    for group, arr in layout.items():
        if not np.isfinite(arr).all():
            raise ValueError(group)
        totals[group.rstrip("0123456789")] += len(arr)
    files = []
    folder = CONTENT / level
    for f in sorted(folder.rglob("*")):
        if f.is_file():
            files.append(
                {"name": f.relative_to(folder).as_posix(), "sha256": digest(f)}
            )
    wanted = {"L_" + level + ".umap", "ground.bin"}
    for source, kind in [
        (PROJECT / "Saved/Realm", "Meshes"),
        (OUT / "maps", "Textures"),
    ]:
        manifest = read(source / "manifest.json")
        for item in manifest["files"] if kind == "Textures" else manifest:
            if digest(source / item["file"]) != item["sha256"]:
                raise ValueError(item["file"])
            wanted.add(kind + "/" + Path(item["file"]).stem + ".uasset")
    wanted.update(
        "Materials/M_R_" + role + ".uasset"
        for role in ["metal", "cast", "wood", "leaves", "paving", "asphalt"]
    )
    if {i["name"] for i in files} != wanted:
        raise ValueError("Unexpected package set")
    if digest(folder / "ground.bin") != digest(OUT / "ground.bin"):
        raise ValueError("Stale collision grid")
    a, b = [np.fromfile(CONTENT / k / "ground.bin", dtype="u1") for k in [BASE, level]]
    n = 6880 * 4120
    changed = a[:n] != b[:n]
    if (
        not np.array_equal(a[n:], b[n:])
        or not changed.any()
        or not np.all(b[:n][changed] == 1)
        or not np.isin(a[:n][changed], [0, 3]).all()
    ):
        raise ValueError("Road or terrain altered")
    views = captures(OUT, BASE, level)
    summary = {
        "level": level,
        "views": views,
        "street": totals,
        "files": files,
        "cells": int(changed.sum()),
        "roads": read(OUT / "road_counts.json"),
    }
    (dest / "verified.json").write_text(json.dumps(summary, indent=2))
    print(
        level,
        len(views),
        "pairs",
        len(files),
        "files",
        sum(totals.values()),
        "objects",
        totals,
    )
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("level")
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    summary = check(args.level)
    if not args.check_only:
        publish(
            summary,
            OUT,
            [
                ("Materials", OUT / BASE / "performance.json"),
                ("Streets", OUT / args.level / "performance.json"),
            ],
        )
