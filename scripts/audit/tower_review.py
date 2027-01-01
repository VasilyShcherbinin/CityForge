"""Check the installed geometry against the source, the survey and the parent UE captures."""

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import quality
import roof_compare as rc
from finish_review import PROJECT, digest, read
from portrait_review import require
from realm_review import captures

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unreal"))
import civic_tower
from exclude_union import array

OUT = Path("runs/tower")
BASE = "SurveyPrecinct03"
CONTENT = PROJECT / "Content/CityForge"
SRC = PROJECT / "Saved/Tower"


def survey():
    rc.verified(rc.SOURCE)
    height = np.load(rc.STUDY / rc.PROFILE)["heights"]
    terrain = np.load(rc.STUDY / rc.DTM)["cm"]
    i, j = np.mgrid[205:215, 1035:1045]
    require(np.all(height[i, j] != -32768), "Invalid profile cells")
    observed = ((height[i, j].astype(float) + terrain[i, j]) / 100).ravel()
    xy = np.column_stack([rc.WEST + j.ravel() + 0.5, rc.NORTH - i.ravel() - 0.5])
    high = observed > 45
    require(high.sum() == 37, "Expected 37 surveyed high cells")
    results = {}
    for name in ("before", "after"):
        triangles = np.load(SRC / (name + ".npy"))
        model = rc.roof_hits(triangles, xy)
        peak = float(triangles[:, :, 2].max())
        require(abs(peak - civic_tower.PEAK) < 0.001, "Tower height changed")
        results[name] = {
            "peak": peak,
            "high_cells": int((model > 45).sum()),
            "different": int(np.sum((model > 45) != high)),
            "high": rc.metrics(model[high], observed[high]),
            "all": rc.metrics(model, observed),
        }
    require(
        results["after"]["different"] < results["before"]["different"]
        and results["after"]["high"]["hits"] == 37
        and results["after"]["high"]["median_abs_m"] < 0.5,
        results,
    )
    return results


def audit(level, stats):
    data = read(Path("runs/quality") / BASE / "audit.json")
    require(data["version"] == BASE and len(data["buildings"]) == 4978, "Audit parent")
    index = {r["id"]: r for r in data["buildings"]}
    data["overlays"]["tower"] = digest(OUT / level / "verified.json")
    data["version"] = level
    for key, pose, source, observation in [
        (
            "way/251430777",
            "South",
            "https://www.geograph.org.uk/photo/3765449",
            "The H-shaped lower returns now stop at the stepped podium. A single tapering shaft rises above them.",
        ),
        (
            "way/251430771",
            "Dial",
            "https://www.geograph.org.uk/photo/4049147",
            "The clock stage has four pale dials, dark hands, a narrower louvred belfry and an overhanging copper roof.",
        ),
        (
            "way/251061517",
            "Havelock",
            "https://commons.wikimedia.org/wiki/File:Southampton-CivicCentre-West.jpg",
            "The western portal, suspended lantern, steps and flanking windows now face Havelock Road.",
        ),
    ]:
        row = index[key]
        row["comparison"] = "../../tower/index.html#" + pose
        row["reason"] = observation
        row["reference"]["secondary"] = source
        row["reference"]["change"] = (
            observation + " The earlier roof check describes SurveyCentre10."
        )
        if key != "way/251061517":
            row["extras"].append(
                f"Shared tower study at {level}. At the 37 LiDAR cells above 45 m ODN the median roof difference is {stats['after']['high']['median_abs_m']:.2f} m. The survey does not resolve individual mouldings."
            )
    quality.write(data, Path("runs/quality") / level)


def check(level):
    require(re.fullmatch("SurveyTower[A-Za-z0-9]+", level), level)
    dest = OUT / level
    folder = CONTENT / level
    old = read(OUT / BASE / "surfaces.json")
    require(old == read(Path("runs/precinct") / BASE / "surfaces.json"), "Wrong parent")
    new = read(dest / "surfaces.json")
    changes = read(dest / "expected.json")
    require(
        old | changes == new and len(changes) == 7 and len(new) == len(old) + 3,
        "Reopened map",
    )
    for field in ("instances.json", "trees.json", "sky.json"):
        require(read(OUT / BASE / field) == read(dest / field), field)
    parent = (CONTENT / BASE / "ground.bin").read_bytes()
    ground = (folder / "ground.bin").read_bytes()
    require(civic_tower.drive_grid(parent) == ground, "Ground differs")
    changed = int(
        np.count_nonzero(np.frombuffer(ground, "u1") != np.frombuffer(parent, "u1"))
    )
    require(0 < changed <= 144, "Stair grid")
    manifest = read(dest / "manifest.json")
    require(manifest == read(SRC / "manifest.json"), "Wrong staging")
    inventory = {f"L_{level}.umap", "ground.bin"}
    removed = added = 0
    tris = []
    for item in manifest:
        path = SRC / item["file"]
        inventory.add("Meshes/" + path.stem + ".uasset")
        require(digest(path) == item["sha256"], path)
        name = item.get("replaces", path.stem)
        if "replaces" in item:
            require(digest(Path(item["original"])) == item["source"], name)
            mesh, material, count = old[name]
            require(
                mesh == item["previous"]
                and count == item["triangles"] + item["removed"],
                name,
            )
            removed += item["removed"]
        else:
            material = old["SM_CF_Centre_" + item["role"]][1]
            added += item["triangles"]
            tris.append(array(path.read_bytes(), "Vertices").reshape(-1, 3, 3) / 100)
        require(changes[name] == [path.stem, material, item["triangles"]], name)
    require(
        removed == 3358
        and np.allclose(
            np.concatenate(tris), np.load(SRC / "after.npy"), atol=0.0002, rtol=0
        ),
        "Registration",
    )
    files = [
        {"name": p.relative_to(folder).as_posix(), "sha256": digest(p)}
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    ]
    require(len(files) == 9 and {f["name"] for f in files} == inventory, "Files")
    views = captures(OUT, BASE, level, count=8, scale=2)
    stats = survey()
    summary = {
        "level": level,
        "files": files,
        "views": views,
        "added": added,
        "removed": removed,
        "ground_cells": changed,
        "survey": stats,
        "poses": digest(OUT / "poses.json"),
    }
    (dest / "verified.json").write_text(json.dumps(summary, indent=2))
    html = Path(__file__).with_name("tower_review.html").read_text(encoding="utf8")
    (OUT / "index.html").write_text(
        html.replace("__DATA__", json.dumps(summary)), encoding="utf8"
    )
    audit(level, stats)
    print(
        level,
        added,
        removed,
        changed,
        "mismatched high cells",
        stats["before"]["different"],
        stats["after"]["different"],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("level")
    check(parser.parse_args().level)
