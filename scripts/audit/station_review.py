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
from exclude_union import array

OUT = Path("runs/station")
BASE = "SurveyTower02"
CONTENT = PROJECT / "Content/CityForge"
SRC = PROJECT / "Saved/Station"


ID = "way/190710068"


def survey():
    report = rc.verified(rc.SOURCE)
    site = rc.footprint(ID, report["origin_bng"])
    area, margin = rc.inset(site)
    with (
        np.load(rc.STUDY / rc.PROFILE) as height,
        np.load(rc.STUDY / rc.DTM) as terrain,
    ):
        xy, observed, _ = rc.samples(area, height["heights"], terrain["cm"])
    results = {"margin": margin}
    predictions = {}
    for name in ("before", "after"):
        triangles = np.load(SRC / (name + ".npy"))
        model = rc.roof_hits(triangles, xy)
        results[name] = rc.metrics(model, observed)
        predictions[name] = model
    require(results["before"]["hits"] == len(xy) == 4037, results)
    # The shortened stair exposes existing pavement inside the OSM outline.
    # Keep these misses visible, and compare like for like on shared points.
    shared = np.isfinite(predictions["after"])
    a = np.deg2rad(-32.68)
    dx, dy = (xy[~shared] - [-1821.76, 1212.91]).T
    x = dx * np.cos(a) + dy * np.sin(a)
    y = -dx * np.sin(a) + dy * np.cos(a)
    require(
        len(x) == 4 and np.all((x > 38.5) & (x < 39.3) & (y > -10.1) & (y < -4)),
        results,
    )
    results["uncovered_apron_xy"] = xy[~shared].tolist()
    results["paired"] = {
        name: rc.metrics(model[shared], observed[shared])
        for name, model in predictions.items()
    }
    for field in ("median_abs_m", "mean_abs_m", "over_3m"):
        require(
            results["paired"]["after"][field] < results["paired"]["before"][field],
            results,
        )
    return results


def audit(level, stats):
    data = read(Path("runs/quality") / BASE / "audit.json")
    require(data["version"] == BASE and len(data["buildings"]) == 4978, "Audit parent")
    (row,) = [r for r in data["buildings"] if r["id"] == ID]
    require(
        row["grade"] == "C"
        and all(
            row["revision"]["revised"][k] == stats["before"][k]
            for k in ("hits", "median_abs_m", "mean_abs_m", "abs_quantiles_m")
        ),
        "Station baseline",
    )
    data["overlays"]["station"] = digest(OUT / level / "verified.json")
    data["version"] = level
    row["comparison"] = "../../station/index.html#Entrance"
    row["grade"] = "B"
    row["tags"].remove("generic")
    row["reason"] = (
        "Recognisable by the projecting pale frame, alternating screen fins, dark bronze window groups and stepped brick approach."
    )
    row["reference"].update(
        secondary="https://www.geograph.org.uk/photo/2293418",
        change="Six rows of windows on the long elevation, contrasting strip windows on the return and a recessed entrance behind the brick sign.",
        unknown="West end, roof equipment, lettering, exact bay spacing and stair dimensions remain approximate.",
    )
    row["revision"]["revised"] = stats["after"]
    row["extras"].append(
        f"Station study at {level}. Median absolute roof difference {stats['after']['median_abs_m']:.2f} m. {stats['after']['over_3m']} of 4033 shared points still differ by over 3 m. Four more fall on the paved approach outside the new mesh."
    )
    quality.write(data, Path("runs/quality") / level)


def check_apron(triangles, ground):
    # The outer steps, sign and steel posts must stay on blocked cells.
    # Test the actual FBX positions against the drive plugin's 50 cm grid.
    p = triangles.reshape(-1, 3)
    a = np.deg2rad(-32.68)
    local_x = (p[:, 0] + 1821.76) * np.cos(a) + (p[:, 1] - 1212.91) * np.sin(a)
    x, y, _ = p[local_x > 33].T
    grid = np.frombuffer(ground, "u1", 4120 * 6880).reshape(4120, 6880)
    i, j = ((1600 - y) * 2).astype(int), ((2240 + x) * 2).astype(int)
    require(len(x) > 100 and np.all(grid[i, j] == 1), "Check apron clearance")
    return len(x)


def check(level):
    require(re.fullmatch("SurveyStation[A-Za-z0-9]+", level), level)
    dest = OUT / level
    folder = CONTENT / level
    old = read(OUT / BASE / "surfaces.json")
    require(old == read(Path("runs/tower") / BASE / "surfaces.json"), "Wrong parent")
    new = read(dest / "surfaces.json")
    changes = read(dest / "expected.json")
    require(
        old | changes == new and len(changes) == 13 and len(new) == len(old) + 7,
        "Reopened map",
    )
    for field in ("instances.json", "trees.json", "sky.json"):
        require(read(OUT / BASE / field) == read(dest / field), field)
    parent = (CONTENT / BASE / "ground.bin").read_bytes()
    ground = (folder / "ground.bin").read_bytes()
    require(ground == parent, "Ground differs")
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
            actor = {"jade": "SM_W_jade", "pane": "SM_P_pane"}.get(
                item["role"], "SM_CF_Centre_" + item["role"]
            )
            material = old[actor][1]
            added += item["triangles"]
            tris.append(array(path.read_bytes(), "Vertices").reshape(-1, 3, 3) / 100)
        require(changes[name] == [path.stem, material, item["triangles"]], name)
    require(
        removed == 18690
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
    require(len(files) == 15 and {f["name"] for f in files} == inventory, "Files")
    views = captures(OUT, BASE, level, count=8, scale=2)
    stats = survey()
    summary = {
        "level": level,
        "files": files,
        "views": views,
        "added": added,
        "removed": removed,
        "ground_cells": 0,
        "apron_vertices": check_apron(np.concatenate(tris), ground),
        "survey": stats,
        "poses": digest(OUT / "poses.json"),
    }
    (dest / "verified.json").write_text(json.dumps(summary, indent=2))
    html = Path(__file__).with_name("station_review.html").read_text(encoding="utf8")
    (OUT / "index.html").write_text(
        html.replace("__DATA__", json.dumps(summary)), encoding="utf8"
    )
    audit(level, stats)
    print(level, added, removed, stats)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("level")
    check(parser.parse_args().level)
