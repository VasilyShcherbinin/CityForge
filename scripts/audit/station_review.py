"""Check the installed geometry against the source, the survey and the parent UE captures."""

import argparse
import hashlib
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
import shapely as sh
from exclude_union import array
from station_forecourt import LAMP, POSTS, TREES, placed
from station_ground import update

OUT = Path("runs/station")
BASE = "SurveyTower02"
PRIOR = "SurveyStation04"
FIT = OUT / "fit"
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
    data = read(Path("runs/quality") / PRIOR / "audit.json")
    require(data["version"] == PRIOR and len(data["buildings"]) == 4978, "Audit parent")
    (row,) = [r for r in data["buildings"] if r["id"] == ID]
    require(
        row["grade"] == "B"
        and row["revision"]["revised"]
        == read(OUT / PRIOR / "verified.json")["survey"]["after"],
        "Prior station review",
    )
    data["version"] = level
    data["overlays"]["station"] = digest(OUT / level / "verified.json")
    row["comparison"] = "../../station/fit/index.html#Facey"
    row["grade"] = "P"
    row["reason"] = (
        "Photographically Matched for the public entrance in March 2011. See the Facey view and the junction check."
    )
    row["reference"].update(
        secondary="https://www.geograph.org.uk/photo/2293406",
        change="The open crown, six glazing courses, offset fins, pale entrance surrounds, brick sign, steps and sloping return are compared with Peter Facey's entrance photograph.",
        unknown="The west end and concealed parts of the side elevations are inferred. The street layout, planting, glazing colour and sign artwork still vary from the photograph.",
    )
    row["revision"]["revised"] = stats["after"]
    row["extras"].append(
        f"Public entrance study at {level}. Median roof difference {stats['after']['median_abs_m']:.2f} m, with {stats['after']['over_3m']} of 4033 samples over 3 m. Four points on the approach remain outside the mesh."
    )
    quality.write(data, Path("runs/quality") / level)


def check_apron(triangles, ground):
    # The outer steps, sign and steel posts must stay on blocked cells.
    # Test the actual FBX positions against the drive plugin's 50 cm grid.
    p = triangles.reshape(-1, 3)
    a = np.deg2rad(-32.68)
    local_x = (p[:, 0] + 1821.76) * np.cos(a) + (p[:, 1] - 1212.91) * np.sin(a)
    # Test ground contacts, excluding flush tree grilles, twigs and lamp heads.
    mask = (local_x > 33) & (p[:, 2] < 7.2)
    for point in TREES:
        x, y = placed(sh.Point(point)).coords[0]
        mask &= np.hypot(p[:, 0] - x, p[:, 1] - y) > 0.96
    x, y, _ = p[mask].T
    grid = np.frombuffer(ground, "u1", 4120 * 6880).reshape(4120, 6880)
    i, j = ((1600 - y) * 2).astype(int), ((2240 + x) * 2).astype(int)
    require(len(x) > 100 and np.all(grid[i, j] == 1), "Check apron clearance")
    for point in [*TREES, LAMP, *POSTS]:
        u, v = placed(sh.Point(point)).coords[0]
        require(grid[int((1600 - v) * 2), int((2240 + u) * 2)] == 1, point)
    return len(x)


def check(level, publish=False):
    require(re.fullmatch("SurveyStation[A-Za-z0-9]+", level), level)
    dest = OUT / level
    folder = CONTENT / level
    old = read(OUT / BASE / "surfaces.json")
    require(old == read(Path("runs/tower") / BASE / "surfaces.json"), "Wrong parent")
    new = read(FIT / level / "surfaces.json")
    changes = read(dest / "expected.json")
    require(
        old | changes == new and len(changes) == 13 and len(new) == len(old) + 7,
        "Reopened map",
    )
    for field in ("instances.json", "trees.json", "sky.json"):
        require(read(OUT / BASE / field) == read(FIT / level / field), field)
    previous = read(FIT / PRIOR / "surfaces.json")
    require(
        previous == read(OUT / PRIOR / "surfaces.json")
        and previous | changes == new
        and previous.keys() == new.keys(),
        "Unexpected change outside station",
    )
    for field in ("instances.json", "trees.json", "sky.json"):
        require(read(FIT / PRIOR / field) == read(FIT / level / field), field)
    parent = (CONTENT / PRIOR / "ground.bin").read_bytes()
    ground = (folder / "ground.bin").read_bytes()
    require(ground == update(parent), "Ground differs")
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
            if item["role"] == "jade":
                material = f"/Game/CityForge/{level}/Materials/M_PS_screen.M_PS_screen"
                inventory.add("Materials/M_PS_screen.uasset")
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
    require(len(files) == 16 and {f["name"] for f in files} == inventory, "Files")
    views = captures(FIT, PRIOR, level, count=11, scale=2)
    evidence = read(Path("studies/west/station-photos.json"))
    for ref in evidence:
        require(digest(OUT / "refs" / ref["file"]) == ref["sha256"], ref["file"])
    stats = survey()
    summary = {
        "level": level,
        "files": files,
        "views": views,
        "added": added,
        "removed": removed,
        "ground_cells": int(
            np.count_nonzero(np.frombuffer(ground, "u1") != np.frombuffer(parent, "u1"))
        ),
        "photos": evidence,
        "apron_vertices": check_apron(np.concatenate(tris), ground),
        "survey": stats,
        "poses": digest(FIT / "poses.json"),
    }
    (dest / "verified.json").write_text(json.dumps(summary, indent=2))
    html = Path(__file__).with_name("station_review.html").read_text(encoding="utf8")
    (FIT / "index.html").write_text(
        html.replace("__DATA__", json.dumps(summary)), encoding="utf8"
    )
    inputs = {
        p: hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for p in [
            "studies/west/station-photos.json",
            "scripts/unreal/police_station.py",
            "scripts/unreal/station_forecourt.py",
            "scripts/unreal/station_ground.py",
            "scripts/unreal/station_views.py",
            "scripts/unreal/precinct_level.py",
        ]
    }
    inputs["geometry"] = digest(SRC / "after.npy")
    inputs["poses"] = summary["poses"]
    (dest / "inputs.json").write_text(json.dumps(inputs, indent=2))
    if publish:
        decision = read(Path("studies/west/station-match.json"))
        require(
            decision["id"] == ID
            and decision["grade"] == "P"
            and decision["inputs"] == inputs,
            "Review changed evidence before grading",
        )
        audit(level, stats)
    print(level, added, removed, stats)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("level")
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    check(args.level, args.publish)
