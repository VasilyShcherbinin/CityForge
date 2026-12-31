"""Verify the saved Old Town map against the pinned city register and survey."""

import csv
import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import quality
import roof_compare as rc
import trimesh
from PIL import Image
from quality import digest, read

BASE = "SurveyParade01"
OUT = Path("runs/oldtown")
PROJECT = Path("unreal/CityForge")
STUDY = Path("studies/old-town")
QUALITY = Path("runs/quality")


def evidence():
    data = {}
    for f in sorted(STUDY.glob("*.json")):
        if f.stem == "review":
            continue
        source = read(f)
        if source.keys() & data.keys():
            raise ValueError(f)
        data.update(source)
    if data.keys() != set(read(OUT / "baseline.json")["ids"]):
        raise ValueError("Scope")
    return data


def roofs(folder, root=OUT, *, secondary=None, dated=None):
    """Per-ID v2 plus revised mesh. No neighbouring roofs or props from other IDs."""
    report = rc.verified(rc.SOURCE)
    rows = {r["id"]: r for r in report["extension"]}
    scene = trimesh.load_scene(rc.SOURCE / "model.glb", process=False)
    mesh = read(folder / "geometry.json")
    outlines = rc.footprints(mesh, report["origin_bng"])
    tri = np.load(folder / "geometry.npy")
    with np.load(rc.STUDY / rc.DTM) as f, np.load(rc.STUDY / rc.PROFILE) as g:
        terrain, heights = f["cm"], g["heights"]
    stats = {}
    for i, key in enumerate(read(root / "baseline.json")["ids"], 1):
        if key not in mesh:
            continue
        a = mesh[key]
        site, margin = rc.inset(outlines[key])
        xy, obs, _ = rc.samples(site, heights, terrain)
        orig = rc.indexed(scene, rows[key])
        new = tri[a["start"] : a["end"]].astype(float)
        if not a["replaced"]:
            new = np.concatenate([orig, new])
        stats[key] = dict(
            margin=margin,
            **{
                k: rc.metrics(rc.roof_hits(v, xy), obs)
                for k, v in [("v2", orig), ("revised", new)]
            },
        )
        if secondary and key in secondary:
            import city_survey

            stats[key]["ea2024"] = city_survey.compare(site, secondary[key], new)
        if dated and key in dated:
            import city_change

            stats[key]["dated"] = city_change.compare(site, xy, obs, new, dated[key])
    return stats


def sound(f):
    return (
        f["hits"] >= 8
        and f["coverage"] >= 0.9
        and f["median_abs_m"] <= 2
        and f["fraction_over_3m"] <= 0.25
    )


if __name__ == "__main__" and "--survey" in sys.argv:
    folder = PROJECT / "Saved/OldTown"
    stats = roofs(folder)
    (OUT / "roof-test.json").write_text(json.dumps(stats))
    keys = read(OUT / "baseline.json")["ids"]
    for i, k in enumerate(keys, 1):
        if k in stats and (
            not sound(stats[k]["revised"]) or i in (18, 38, 58, 89, 163, 164, 204)
        ):
            print(
                i,
                [
                    (s["hits"], s["cells"], s["median_abs_m"], s["over_3m"])
                    for s in (stats[k]["v2"], stats[k]["revised"])
                ],
            )


def inventory(level):
    folder = OUT / level
    parent = OUT / BASE
    changes = read(folder / "expected.json")
    if read(parent / "surfaces.json") | changes != read(folder / "surfaces.json"):
        raise ValueError("Mesh or material")
    if read(parent / "sky.json") != read(folder / "sky.json"):
        raise ValueError("Lighting")
    trees = read(parent / "trees.json")
    instances = read(parent / "instances.json")
    square = read(folder / "square.json")
    for part in ("bark", "foliage"):
        name = "SM_CF_TreeG2_" + part
        instances[name][0] += 1
        trees[name].append([*square["tree"], 1.07, 1.07, 1.26])
    if instances != read(folder / "instances.json"):
        raise ValueError("Instances")
    actual = read(folder / "trees.json")
    if actual.keys() != trees.keys() or any(
        not np.allclose(actual[k], v, atol=0.0001, rtol=0) for k, v in trees.items()
    ):
        raise ValueError("Trees")
    content = PROJECT / "Content/CityForge"
    before = np.fromfile(content / BASE / "ground.bin", dtype="u1")
    after = np.fromfile(content / level / "ground.bin", dtype="u1")
    diff = np.flatnonzero(before != after)
    if (
        not len(diff)
        or (diff >= 4120 * 6880).any()
        or before[diff].any()
        or (after[diff] != 1).any()
    ):
        raise ValueError("Ground")
    return packages(level, folder, PROJECT / "Saved/OldTown"), len(diff)


def packages(level, folder, saved):
    content = PROJECT / "Content/CityForge"
    names = {"ground.bin", f"L_{level}.umap"}
    for item in read(folder / "manifest.json"):
        names.add(f"Meshes/{Path(item['file']).stem}.uasset")
        if digest(saved / item["file"]) != item["sha256"]:
            raise ValueError(item["file"])
    files = [
        {"name": p.relative_to(content / level).as_posix(), "sha256": digest(p)}
        for p in sorted((content / level).rglob("*"))
        if p.is_file()
    ]
    if names != {i["name"] for i in files}:
        raise ValueError("Incomplete map")
    return files


def captures(level, root=OUT, base=BASE, minimum=285):
    def inspect_pair(spec):
        name = spec["name"]
        view = {"name": name}
        for stage, rev in [("before", base), ("after", level)]:
            path = root / rev / (name + ".png")
            with Image.open(path) as im:
                if (
                    list(im.size) != spec["size"]
                    or im.convert("L").getextrema()[1] < 60
                ):
                    raise ValueError(path)
            view[stage] = path.relative_to(root).as_posix()
            view[stage + "_hash"] = digest(path)
        return view

    # Each worker owns its PIL images. Preserve pose order and propagate errors.
    with ThreadPoolExecutor(max_workers=6) as pool:
        views = list(pool.map(inspect_pair, read(root / "poses.json")))
    if len(views) != len({row["name"] for row in views}) or len(views) < minimum:
        raise ValueError("Camera list")
    return views


def publish(level):
    import re

    import citywide
    import oldtown_gallery

    if not re.fullmatch("SurveyOldTown[A-Za-z0-9]+", level):
        raise ValueError(level)
    folder = OUT / level
    if (
        digest(QUALITY / BASE / "audit.json")
        != read(OUT / "baseline.json")["audit_sha256"]
    ):
        raise ValueError("Parent audit changed")
    data = read(QUALITY / BASE / "audit.json")
    if data["version"] != BASE or len(data["buildings"]) != 4978:
        raise ValueError(BASE)
    keys = read(OUT / "baseline.json")["ids"]
    notes = evidence()
    decisions = read(STUDY / "review.json")
    mesh = read(folder / "geometry.json")
    stats = roofs(folder)
    files, count = inventory(level)
    views = captures(level)
    report = {
        "level": level,
        "files": files,
        "views": views,
        "ground_added": count,
        "survey": stats,
        "sources": {f.name: digest(f) for f in sorted(STUDY.glob("*.json"))},
    }
    out = folder / "verified.json"

    data.update(
        version=level, defaultFilter="all", oldTownGallery="../../oldtown/index.html"
    )

    index = {r["id"]: r for r in data["buildings"]}
    if decisions.keys() - set(keys):
        raise ValueError("Unknown review IDs")
    for i, key in enumerate(keys, 1):
        row = index[key]
        e = notes[key]
        new = decisions.get(key)
        scope = e.get("scope", "direct" if e.get("eye") else "context")
        row["oldtown"] = {
            "camera": f"O{i:03}",
            "scope": scope,
            "prior": row["grade"],
            "geometry": mesh.get(key),
            "survey": stats.get(key),
        }
        row["tags"] = sorted(set(row["tags"]) | {"oldtown", "comparison"})
        row["comparison"] = "../../oldtown/index.html#" + key
        if row.get("reference"):
            row["oldtown"]["prior_reference"] = row["reference"]
        row["reference"] = {
            k: e.get(k, "")
            for k in ["title", "url", "secondary", "observed", "change", "unknown"]
        }
        if key not in mesh:
            row["reference"]["change"] = (
                "Prior geometry retained. No verified replacement in this pass."
            )
        elif scope in {"group", "context"}:
            row["reference"]["change"] = "Street study. " + e.get("change", "")
        if key in stats:
            metric = stats[key]["revised"]
            row["extras"].append(
                f"Old Town survey of this ID against v2 plus the study. Median absolute error {metric['median_abs_m']} m at {metric['hits']} of {metric['cells']} valid samples. {metric['over_3m']} exceed 3 m."
            )
        row["extras"].append(
            f"Old Town O{i:03}. Evidence scope {scope}. " + e.get("unknown", "")
        )
        if key in mesh:
            row["extras"].append(
                f"Old Town study adds {mesh[key]['end'] - mesh[key]['start']} triangles. Original v2 fit and flags are retained for comparison."
            )
            row["tags"] = sorted(set(row["tags"]) | {"comparison", "reference"})
        if new:
            if key not in mesh or not e["url"] or new["grade"] not in {"B", "C", "P"}:
                raise ValueError(key)
            if new["grade"] == "P" and (not e.get("secondary") or not e.get("eye")):
                raise ValueError("Missing landmark comparison")
            if (
                new["grade"] in {"P", "B"}
                and not sound(stats[key]["revised"])
                and not new.get("exception")
            ):
                raise ValueError("Review roof " + key)
            row.update(grade=new["grade"], reason=new["reason"], evidence=e["title"])
            if new.get("exception"):
                row["extras"].append(new["exception"])
        elif key == keys[268]:
            row["reason"] = (
                "The two parcels have a common edge and zero area overlap. The survey and proposed works leave the current roof unresolved."
            )
        elif row["grade"] == "C" and key in mesh:
            row["reason"] = "Updated street face. " + e["unknown"]
    out.write_text(json.dumps(report, indent=1))
    data["overlays"]["oldtown"] = digest(out)
    print(Counter(index[key]["grade"] for key in keys))
    export_csv(folder / "old-town.csv", keys, index, notes, mesh, stats)
    quality.write(data, QUALITY / level)
    citywide.publish((QUALITY / level).resolve())
    oldtown_gallery.write(level)


def export_csv(path, keys, index, notes, mesh, stats, field="oldtown", root=OUT):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        table = csv.writer(f)
        table.writerow(
            [
                "Camera",
                "ID",
                "Name or location",
                "Street",
                "Evidence",
                "Before",
                "After",
                "Geometry",
                "Reason",
                "Survey median v2 (m)",
                "Survey median study (m)",
                "Survey coverage",
                "Samples over 3 m",
                "Uncertainty",
                "Primary",
                "Secondary",
                "Comparison",
            ]
        )
        for key in keys:
            row = index[key]
            study = row[field]
            e = notes[key]
            shape = mesh.get(key)
            treatment = (
                study.get("treatment", "Retained")
                if not shape
                else ("Replacement" if shape["replaced"] else "Overlay")
            )
            old = stats.get(key, {}).get("v2", {})
            fit = stats.get(key, {}).get("revised", {})
            table.writerow(
                [
                    study["camera"],
                    key,
                    e["title"],
                    row["street"],
                    study["scope"],
                    study["prior"],
                    row["grade"],
                    treatment,
                    row["reason"],
                    old.get("median_abs_m"),
                    fit.get("median_abs_m"),
                    fit.get("coverage"),
                    fit.get("over_3m"),
                    e["unknown"],
                    e["url"],
                    e.get("secondary", ""),
                    (root / "index.html").resolve().as_uri() + "#" + key,
                ]
            )


if __name__ == "__main__" and "--survey" not in sys.argv:
    publish(sys.argv[1])
