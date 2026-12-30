"""Verify the saved district before applying its individual building decisions."""

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

import quality
from realm_review import captures

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unreal"))
from centre_followup import measure, publish_followup, research
from centre_roofs import SAVED
from centre_views import AUDIT, BASE, OUT, STUDY, read, sites

CONTENT = quality.SAVED.parent / "Content/CityForge"
PARTS = ["south", "mid", "north"]


def verify(level):
    if not re.fullmatch("SurveyCentre[A-Za-z0-9]+", level):
        raise ValueError(level)
    dest = OUT / level
    before = OUT / BASE
    changes = read(dest / "expected.json")["meshes"]
    old = read(before / "surfaces.json")
    current = read(dest / "surfaces.json")
    if old | changes != current:
        raise ValueError("Meshes on reload")
    for name in ("trees", "instances", "sky"):
        if read(before / (name + ".json")) != read(dest / (name + ".json")):
            raise ValueError(name)
    folder = CONTENT / level
    if quality.digest(folder / "ground.bin") != quality.digest(OUT / "ground.bin"):
        raise ValueError("Ground")
    adds = read(SAVED / "manifest.json")["files"]
    replace = read(SAVED / "replaced.json")
    wanted = {"L_" + level + ".umap", "ground.bin"}
    for item in adds + replace:
        name = Path(item["file"]).stem
        wanted.add(f"Meshes/{name}.uasset")
        actor = item.get("actor", name)
        if current[actor][0] != name:
            raise ValueError(actor)
        if actor in old:
            if (
                old[actor][2] - current[actor][2] != item["removed"]
                or old[actor][1] != current[actor][1]
            ):
                raise ValueError(actor)
        elif current[actor][2] != item["triangles"]:
            raise ValueError(actor)
    files = [
        {"name": p.relative_to(folder).as_posix(), "sha256": quality.digest(p)}
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    ]
    if {f["name"] for f in files} != wanted:
        raise ValueError("Package mismatch")
    views = captures(OUT, BASE, level, count=246)
    report = {
        "level": level,
        "base": BASE,
        "views": views,
        "files": files,
        "added": sum(a["triangles"] for a in adds),
        "retired": sum(a["removed"] for a in replace),
        "inputs": {
            str(p): quality.digest(p)
            for p in [
                AUDIT,
                OUT / "poses.json",
                OUT / "roofs.json",
                SAVED / "index.json",
                SAVED / "manifest.json",
                SAVED / "replaced.json",
                *sorted(STUDY.glob("*.json")),
            ]
        },
    }
    (dest / "verified.json").write_text(json.dumps(report, indent=1))
    for f in ("roofs.json", "poses.json"):
        (dest / f).write_bytes((OUT / f).read_bytes())
    print(
        "Verified",
        len(views),
        "pairs",
        len(files),
        "files",
        report["added"],
        report["retired"],
    )
    return views


def merge(suffix):
    d = {}
    for i, s in enumerate(PARTS):
        data = read(STUDY / (s + suffix + ".json"))
        ids = {r["id"] for r in read(OUT / "selection.json")[82 * i : 82 * (i + 1)]}
        if set(data) != ids or len(ids) != 82:
            raise ValueError(s + suffix)
        d.update(data)
    return d


def publish(level, views):
    selected = sites()
    if selected != read(OUT / "selection.json"):
        raise ValueError("Selection changed")
    refs = merge("")
    studies = research(refs)
    prior = read(STUDY / "screen06.json")
    revised = read(STUDY / "revision.json")
    if set(prior) != set(revised) or set(studies) | {
        k for k, d in prior.items() if not d["passed"]
    } != set(prior):
        raise ValueError("Review coverage")
    first = merge("-check")
    decisions = merge("-final")
    notes = STUDY / "followup.json"
    if notes.exists():
        changes = read(notes)
        if not changes.keys() <= decisions.keys():
            raise ValueError("Invalid ID")
        decisions.update(changes)
    data = read(AUDIT)
    city = {r["id"]: r for r in data["buildings"]}
    roofs = read(OUT / "roofs.json")
    items = []
    for row, view, pose in zip(selected, views, read(OUT / "poses.json"), strict=True):
        k = row["id"]
        if k != pose["id"] or view["name"] != pose["name"]:
            raise ValueError(k)
        ref = refs[k]
        trial = first[k]
        r = city[k]
        g = decisions[k]["grade"]
        reason = revised.get(k, decisions[k]["note"])
        if k in studies:
            trial += " SurveyCentre06. " + studies[k]["review"]
        if (
            g not in ("B", "C")
            or not reason.strip()
            or not ref["url"].startswith(("https://", "http://"))
        ):
            raise ValueError(k)
        roof = roofs[k]
        measurement = (
            roof.get("exception")
            or f"Roof median absolute difference {roof['median_abs_m']} m. {roof['over_3m']} of {roof['hits']} cells over 3 m."
        )
        if not roof.get("pass"):
            measurement += " Roof screen unresolved."
        if g == "B" and not roof.get("pass"):
            measurement += " Recognition based on the visible form."
        if k in prior:
            measurement = measure(prior[k], roof)
        status = (
            "flag"
            if not roof["pass"]
            else "fixed"
            if k in prior and not prior[k]["passed"]
            else "stable"
        )
        updated = {"comparison", "reference", "centre"}
        if g == "C":
            updated.add("centreOpen")
        if ref["scope"] == "aerial":
            updated.add("centreAir")
        if not roof.get("pass"):
            updated.add("centreRoof")
        r.update(
            grade=g,
            reason=reason,
            comparison="../../centre/index.html#" + k,
            reference=dict(ref, title=ref["credit"] or "Photographic evidence"),
            tags=sorted(set(r["tags"]) | updated),
            extras=r["extras"] + [measurement],
            centre={"parent": row["grade"], "roof": roof, "camera": pose["name"]},
        )
        items.append(
            dict(
                id=k,
                title={
                    "C014": "11 Castle Way (former Taste of Thailand)",
                    "C052": "Bluestar travel shop",
                    "C127": "Vincents Walk loading entrance",
                    "C176": "Prudential Assurance Buildings",
                    "C188": "Emily Davies halls connector",
                    "C209": "East Park Pavilion",
                    "C214": "Civic Centre tower footprint",
                }.get(pose["name"], r["name"] or r["address"] or r["street"]),
                address=r["address"],
                street=r["street"],
                grade=g,
                reason=reason,
                first=trial,
                evidence=ref,
                roof=measurement,
                roofStatus=status,
                camera=pose["name"],
                **view,
            )
        )
    if len(city) != 4978 or any(
        r != city[r["id"]] for r in read(AUDIT)["buildings"] if r["id"] not in decisions
    ):
        raise ValueError("Unexpected non-centre change")
    payload = json.dumps({"level": level, "rows": items}, allow_nan=False)
    (OUT / "comparison.json").write_text(payload)
    template = Path(__file__).with_name("centre_review.html").read_text(encoding="utf8")
    publish_followup(level, items, template, roofs)
    (OUT / "index.html").write_text(
        template.replace("__DATA__", payload.replace("<", r"\u003c")), encoding="utf8"
    )
    with (OUT / "buildings.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                "camera",
                "id",
                "name",
                "street",
                "previous",
                "grade",
                "evidence",
                "source",
                "credit",
                "decision",
                "limitations",
                "roof",
                "before",
                "after",
            ]
        )
        for row, item in zip(selected, items, strict=True):
            ref = item["evidence"]
            writer.writerow(
                [
                    item["camera"],
                    item["id"],
                    item["title"],
                    item["street"],
                    row["grade"],
                    item["grade"],
                    ref["scope"],
                    ref["url"],
                    ref["credit"],
                    item["reason"],
                    ref["unknown"],
                    item["roof"],
                    item["before"],
                    item["after"],
                ]
            )
    data["version"] = level
    data["overlays"]["centre"] = quality.digest(OUT / "comparison.json")
    quality.write(data, Path("runs/quality") / level)
    print(
        Counter(t["grade"] for t in items),
        Counter(t["evidence"]["scope"] for t in items),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("level")
    args = parser.parse_args()
    views = verify(args.level)
    publish(args.level, views)
