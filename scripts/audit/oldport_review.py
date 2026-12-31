"""Check the Old Town waterfront revision against the reopened parent."""

import json
import re
import sys
from collections import Counter
from pathlib import Path

import citywide
import oldtown_gallery
import oldtown_review as ot
import quality
from quality import digest, read

OUT = Path("runs/oldport")
STUDY = Path("studies/old-port")
BASE = "SurveyOldTown05"
ROLLBACK = "way/183690159"


def inventory(level):
    folder = OUT / level
    parent = OUT / BASE
    if read(parent / "surfaces.json") | read(folder / "expected.json") != read(
        folder / "surfaces.json"
    ):
        raise ValueError("Mesh or material")
    if read(parent / "sky.json") != read(folder / "sky.json"):
        raise ValueError("Sky")
    trees = read(parent / "trees.json")
    instances = read(parent / "instances.json")
    cut = read(folder / "site.json")["remove"]
    count = 0
    for k, t in cut.items():
        if "_bark_" in k:
            if cut[k.replace("_bark_", "_foliage_")] != t:
                raise ValueError(k)
            count += len(t)
        trees[k] = [r for r in trees[k] if r not in t]
        instances[k][0] -= len(t)
    actual = read(folder / "trees.json")
    if (
        count != 15
        or instances != read(folder / "instances.json")
        or trees.keys() != actual.keys()
        or any(sorted(actual[k]) != sorted(t) for k, t in trees.items())
    ):
        raise ValueError("Tree or instance inventory")
    content = ot.PROJECT / "Content/CityForge"
    if digest(content / level / "ground.bin") != digest(content / BASE / "ground.bin"):
        raise ValueError("Ground")
    return ot.packages(level, folder, ot.PROJECT / "Saved/OldPort"), count


def evidence():
    data = {}
    for f in sorted(STUDY.glob("*.json")):
        if f.stem == "review":
            continue
        items = read(f)
        if data.keys() & items.keys():
            raise ValueError(f)
        data.update(items)
    return data


def publish(level):
    if not re.fullmatch("SurveyOldPort[A-Za-z0-9]+", level):
        raise ValueError(level)
    folder = OUT / level
    pin = read(OUT / "baseline.json")
    audit = ot.QUALITY / BASE / "audit.json"
    if pin["level"] != BASE or digest(audit) != pin["audit_sha256"]:
        raise ValueError("Parent")
    data = read(audit)
    index = {r["id"]: r for r in data["buildings"]}
    if data["version"] != BASE or len(index) != 4978:
        raise ValueError(BASE)
    notes = evidence()
    decisions = read(STUDY / "review.json")
    mesh = read(folder / "geometry.json")
    keys = [key for key in pin["ids"] if key in notes]
    cams = {s["id"]: s["name"] for s in read(OUT / "poses.json") if s.get("id")}
    if (
        len(keys) != 22
        or set(keys) != notes.keys()
        or notes.keys() != cams.keys()
        or decisions.keys() != mesh.keys()
        or not mesh.keys() <= notes.keys()
    ):
        raise ValueError("Review scope")
    stats = ot.roofs(folder, OUT)
    files, count = inventory(level)
    views = ot.captures(level, OUT, BASE, 30)
    report = {
        "level": level,
        "files": files,
        "views": views,
        "trees_removed": count,
        "survey": stats,
        "sources": {f.name: digest(f) for f in sorted(STUDY.glob("*.json"))},
    }
    out = folder / "verified.json"
    for key in keys:
        row = index[key]
        e = notes[key]
        cam = cams[key]
        if cam != f"P{pin['ids'].index(key) + 1:03}":
            raise ValueError(cam)
        info = row["oldport"] = {
            "camera": cam,
            "scope": e["scope"],
            "prior": row["grade"],
            "geometry": mesh.get(key),
            "survey": stats.get(key),
            "prior_reference": row.get("reference"),
            "prior_comparison": row.get("comparison"),
        }
        row["comparison"] = "../../oldport/index.html#" + key
        row["reference"] = {
            k: e.get(k, "")
            for k in ("title", "url", "secondary", "observed", "change", "unknown")
        }
        row["tags"] = sorted(set(row["tags"]) | {"oldport", "reference", "comparison"})
        row["evidence"] = e["title"]
        if key in mesh or key == ROLLBACK:
            row["extras"] = [t for t in row["extras"] if not t.startswith("Old Town ")]
        if key == ROLLBACK:
            info["treatment"] = "Previous overlay removed"
            row["reason"] = e["change"]
        elif key in mesh:
            d = decisions[key]
            r = stats[key]["revised"]
            if d["grade"] not in {"B", "C", "P"} or not e["url"] or not ot.sound(r):
                raise ValueError(key)
            if d["grade"] in {"B", "P"} and e["scope"] != "direct":
                raise ValueError(key)
            if d["grade"] == "P" and not (e.get("eye") and e.get("secondary")):
                raise ValueError(key)
            row.update(grade=d["grade"], reason=d["reason"])
            row["extras"].append(
                f"Waterfront roof median absolute error {r['median_abs_m']} m at {r['hits']} of {r['cells']} samples. {r['over_3m']} exceed 3 m."
            )
        row["extras"].append(f"Waterfront {cam}. " + e["unknown"])
    out.write_text(json.dumps(report, indent=1))
    data.update(
        version=level, defaultFilter="all", oldTownGallery="../../oldport/index.html"
    )
    data["overlays"]["oldport"] = digest(out)
    ot.export_csv(
        folder / "old-port.csv", keys, index, notes, mesh, stats, "oldport", OUT
    )
    quality.write(data, ot.QUALITY / level)
    citywide.publish((ot.QUALITY / level).resolve())
    oldtown_gallery.write(level, OUT, STUDY, BASE)
    for ids in [keys, pin["ids"], index]:
        print(len(ids), Counter(index[k]["grade"] for k in ids))


if __name__ == "__main__":
    publish(sys.argv[1])
