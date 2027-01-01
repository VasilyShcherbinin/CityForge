"""Validate the reopened Unreal level and publish a versioned Above Bar review."""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import quality
from PIL import Image
from portrait_review import require
from quality import digest, read
from realm_review import captures

OUT = Path("runs/parade")
BASE = "SurveyStation06"
PROJECT = Path("unreal/CityForge")
SRC = PROJECT / "Saved/Parade"
CONTENT = PROJECT / "Content/CityForge"
STUDY = Path("studies/city-centre/three")
APP = Path("demo/grove/centre")


def verify_scene(level):
    dest = OUT / level
    old = read(OUT / BASE / "surfaces.json")
    changes = read(dest / "expected.json")
    require(old == read(Path("runs/station/fit") / BASE / "surfaces.json"), "Parent")
    require(old | changes == read(dest / "surfaces.json"), "Reopened inventory")
    require(len(changes) == 22 and len(changes.keys() - old.keys()) == 6, "Mesh count")
    require(read(dest / "sky.json") == read(OUT / BASE / "sky.json"), "Sky")
    trees = read(OUT / BASE / "trees.json")
    instances = read(OUT / BASE / "instances.json")
    for part in ("bark", "foliage"):
        name = "SM_CF_TreeG2_" + part
        (tree,) = [
            t
            for t in trees[name]
            if abs(t[0] + 1000.33311) < 0.01 and abs(t[1] - 1445.13275) < 0.01
        ]
        trees[name].remove(tree)
        instances[name][0] -= 1
    require(instances == read(dest / "instances.json"), "Instances")
    actual = read(dest / "trees.json")
    require(
        trees.keys() == actual.keys()
        and all(sorted(trees[k]) == sorted(actual[k]) for k in trees),
        "Tree transforms",
    )
    require(
        digest(CONTENT / BASE / "ground.bin") == digest(CONTENT / level / "ground.bin"),
        "Ground",
    )
    for f in read(Path("runs/station") / BASE / "verified.json")["files"]:
        require(digest(CONTENT / BASE / f["name"]) == f["sha256"], f["name"])
    manifest = read(dest / "manifest.json")
    require(manifest == read(SRC / "manifest.json"), "Staging changed")
    inventory = {f"L_{level}.umap", "ground.bin"}
    added = removed = 0
    for item in manifest:
        path = SRC / item["file"]
        inventory.add("Meshes/" + path.stem + ".uasset")
        require(digest(path) == item["sha256"], path)
        name = item.get("replaces", path.stem)
        role = item["role"]
        if "replaces" in item:
            require(digest(Path(item["original"])) == item["source"], name)
            mesh, mat, n = old[name]
            require(mesh == item["previous"] and item["parent_count"] == n, name)
            count = n - item["removed"]
            removed += item["removed"]
        else:
            count = item["triangles"]
            added += count
            if role in ("brick", "ashlar"):
                mat = old["SM_CF_Centre_" + role][1]
            else:
                asset = "M_AB_" + role
                mat = f"/Game/CityForge/{level}/Materials/{asset}.{asset}"
                inventory.add("Materials/" + asset + ".uasset")
            if "atlas" in item:
                atlas = SRC / item["atlas"]["file"]
                require(digest(atlas) == item["atlas"]["sha256"], atlas)
                inventory.add("Textures/" + atlas.stem + ".uasset")
        require(changes[name] == [path.stem, mat, count], name)
    files = [
        {"name": p.relative_to(CONTENT / level).as_posix(), "sha256": digest(p)}
        for p in sorted((CONTENT / level).rglob("*"))
        if p.is_file()
    ]
    require({f["name"] for f in files} == inventory and removed == 23978, "Assets")
    return {
        "level": level,
        "parent": BASE,
        "files": files,
        "removed": removed,
        "added": added,
        "ground_cells": 0,
        "trees_removed": 1,
        "poses": digest(OUT / "poses.json"),
    }


def gallery(dest, decisions, views):
    for stage in ("before", "after"):
        (dest / stage).mkdir(exist_ok=True)
        for v in views:
            with Image.open(OUT / v[stage]) as im:
                im.convert("RGB").save(
                    dest / stage / (v["name"] + ".jpg"), quality=95, subsampling=0
                )
    page = (APP / "compare.html").read_text(encoding="utf8")
    page = (
        page.replace("SurveyTower02", BASE)
        .replace("ThreeCentre01", dest.name)
        .replace("After · Centre01", "After · " + dest.name)
        .replace("Updated Three.js", "Updated Unreal")
        .replace("Explore in 3D", "Explore in Three.js")
        .replace("href='index.html#", "href='../../three/Centre01/index.html#")
        .replace("CITYFORGE / SOUTHAMPTON", "CITYFORGE / SOUTHAMPTON / UNREAL")
        .replace("__REVIEWS__", json.dumps(decisions).replace("<", r"\u003c"))
    )
    (dest / "compare.html").write_text(page, encoding="utf8")


def publish(level, summary):
    dest = OUT / level
    pin = read(OUT / "baseline.json")
    parent = Path("runs/quality") / BASE / "audit.json"
    require(
        pin["level"] == BASE and pin["audit_sha256"] == digest(parent), "Parent audit"
    )
    data = read(parent)
    rows = {r["id"]: r for r in data["buildings"]}
    decisions = read(STUDY / "review.json")
    ids = {d["id"] for d in decisions}
    require(len(ids) == len(decisions) == 20 and ids.issubset(pin["ids"]), "Scope")
    roofs = read(dest / "roof.json")
    require(
        not roofs["low_road_cells"]
        and roofs["manifest"] == digest(dest / "manifest.json"),
        "Roads",
    )
    views = captures(OUT, BASE, level, count=45, scale=2)
    expected = {d["key"] + side for d in decisions for side in ("", "-side")}
    require(
        {v["name"] for v in views}
        == expected | {"Parade", "Tudor", "Bank", "Rooftops", "Entrance"},
        "Views",
    )
    summary.update(
        views=views,
        decisions=digest(STUDY / "review.json"),
        roofs=digest(dest / "roof.json"),
    )
    for d in decisions:
        key = d["key"]
        row = rows[d["id"]]
        model = (APP / (key + ".js")).read_text(encoding="utf8")
        notes = STUDY / (key + ".md")
        require(
            hashlib.sha256(model.encode()).hexdigest() == d["model"]
            and d["url"] in notes.read_text(encoding="utf8"),
            key,
        )
        m = roofs["buildings"][d["id"]]["revised"]
        require(
            m["hits"] >= 8
            and m["coverage"] >= 0.9
            and m["median_abs_m"] <= 2
            and m["fraction_over_3m"] <= 0.25,
            "Roof " + key,
        )
        require(row["grade"] == "B" and d["grade"] in ("B", "P"), key)
        row["parade"] = {
            "label": d["label"],
            "model": d["model"],
            "study": digest(notes),
            "previous": {
                k: row[k]
                for k in ["grade", "reason", "reference", "comparison", "tags"]
            },
            "viewer": "../../three/Centre01/index.html#" + key,
            "survey": roofs["buildings"][d["id"]],
        }
        row["revision"] = row["parade"]["survey"]
        row["grade"] = d["grade"]
        row["reason"] = d["reason"] + " " + d["limits"]
        row["reference"] = {
            "title": d["label"] + " · photograph",
            "url": d["url"],
            "observed": d["reason"],
            "unknown": d["limits"],
        }
        row["comparison"] = f"../../parade/{level}/compare.html#{key}"
        row["extras"].append(
            f"Unreal street review of {d['label']}. Median roof error {m['median_abs_m']:.2f} m ODN. "
            f"{m['over_3m']} of {m['hits']} inset samples differ by over 3 m. "
            "The grade covers the public frontage in the reference period."
        )
        tags = set(row["tags"]) - {"photoPending", "photoMatched"}
        tags.update(
            [
                "parade",
                "comparison",
                "reference",
                "photoRef",
                "photoMatched" if d["grade"] == "P" else "photoPending",
            ]
        )
        row["tags"] = sorted(tags)
    gallery(dest, decisions, views)
    summary.update(
        city_centre=Counter(rows[i]["grade"] for i in pin["ids"]),
        city=Counter(row["grade"] for row in rows.values()),
        reviewed=len(decisions),
    )
    report = dest / "verified.json"
    report.write_text(json.dumps(summary, indent=2))
    data["version"] = level
    data["defaultFilter"] = "centre"
    data["gallery"] = f"../../parade/{level}/compare.html"
    data["overlays"]["parade"] = digest(report)
    quality.write(data, Path("runs/quality") / level)
    print(summary["city_centre"], summary["city"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("level")
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    require(re.fullmatch("SurveyParade[0-9]+", args.level), args.level)
    result = verify_scene(args.level)
    print(args.level, result["added"], result["removed"], len(result["files"]))
    if args.publish:
        publish(args.level, result)
