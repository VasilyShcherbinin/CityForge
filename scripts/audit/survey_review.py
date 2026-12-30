"""Publish a separate Quay03 cohort audit and before/after viewer."""

import argparse
import csv
import json
import re
from pathlib import Path

import quality
from PIL import Image
from quality import digest, read
from suspects import BASE, OUT, SAVED, STUDY

NAMES = {
    1315223105: "Holyrood clock tower",
    1331428377: "Hoglands Park pavilion",
    466122648: "Westquay footbridge",
    445594426: "Cross House",
    345043303: "Trafalgar Dry Dock gate",
    262730624: "Water Gate Tower",
    154314195: "The Compass",
}
RUINS = {
    262730631: (
        "Historic England · Canute's Palace",
        "https://historicengland.org.uk/listing/the-list/list-entry/1340013",
        "Open stone walls and gables replace the enclosed block. Internal openings and rear masonry are approximate.",
    ),
    262730624: (
        "Historic England · Water Gate Tower",
        "https://historicengland.org.uk/listing/the-list/list-entry/1091977",
        "The surviving tower and attached walls have no continuous roof. Openings on the rear are uncertain.",
    ),
    345043303: (
        "Trafalgar Dry Dock · Geograph",
        "https://commons.wikimedia.org/wiki/File:Southampton_from_the_Cruise_Terminal_-_geograph.org.uk_-_5457498.jpg",
        "A low steel caisson with safety rails replaces the building. Details and waterline are estimates.",
    ),
}
HOME = {
    "title": "Crest Nicholson · Centenary Quay plan",
    "url": "https://www.crestnicholson.com/uploads/pdf/media/brochures/24265-development-brochure.pdf#page=5",
    "observed": "The 2022 planning report, scheme plan and a completed Victoria Road façade support townhouses here. The older surface grid does not validate present heights. Rear details are inferred.",
}


def publish(level):
    if not re.fullmatch("Survey[A-Za-z0-9]+", level):
        raise ValueError(level)
    data = read(BASE)
    checks = read(OUT / "checks.json")
    index = read(SAVED / "index.json")
    original = read(SAVED.parent / "SurveyBase/manifest.json")
    if (
        index.keys() != original["removed"].keys()
        or original["model"] != data["model"]
        or data["version"] != "Quay03"
    ):
        raise ValueError("Mixed revisions")
    cameras = read(OUT / "poses.json")
    mapping = read(OUT / "views.json")
    evidence = read(STUDY / "suspect-evidence.json")
    for num, (title, url, observed) in RUINS.items():
        evidence[f"way/{num}"] = {"title": title, "url": url, "observed": observed}
    views = []
    for cam in cameras:
        item = {"name": cam["name"]}
        for phase, folder in [("before", "Quay03"), ("after", level)]:
            file = OUT / folder / (item["name"] + ".png")
            with Image.open(file) as im:
                if im.size != tuple(cam["size"]):
                    raise ValueError(file)
                im.verify()
            item[phase] = file.relative_to(OUT).as_posix()
            item[phase + "_sha256"] = digest(file)
        views.append(item)
    entries = []
    for row in data["buildings"]:
        k = row["id"]
        if k not in checks:
            continue
        no = int(k[4:])
        check = checks[k]
        if check["suspect"] != (row["grade"] == "D"):
            raise ValueError(k)
        group = index.get(k, {}).get("method", "pending")
        if group == "watergate":
            group = "special"
        name = NAMES.get(no, row["name"] or row["address"] or row["street"] or k)
        if no in NAMES:
            row["name"] = name
        ref = HOME if group == "homes" else evidence[k]
        tags = set(row["tags"]) | {"comparison"}
        if check["suspect"]:
            tags.add("cohort")
        if ref.get("url"):
            tags.add("reference")
        view = mapping[k]
        if group == "homes":
            view = (
                "Thornycroft"
                if row["street"] == "John Thornycroft Road"
                else ("VictoriaSouth" if check["bounds"][1] < -335 else "VictoriaNorth")
            )
        more = {
            "homes": ["WoolstonRows", "VictoriaSouth", "VictoriaNorth", "Thornycroft"]
        }.get(group, [])
        if no in (262730631, 262730624):
            more = ["OldTown"]
        if no in (27047638, 102693103):
            more = ["Solent"]
        stats = None
        if group == "plates":
            stats = check["inset"]["paired"]
            old, new = stats["baseline"], stats["revised"]
            if (
                old["hits"] != check["inset"]["baseline"]["hits"]
                or new["median_abs_m"] >= old["median_abs_m"]
                or new["over_3m"] >= old["over_3m"]
            ):
                raise ValueError("No supported improvement " + k)
            row["revision"] = stats
            reason = "Rebuilt as stepped roof plates. Façade details and internal divisions remain approximate."
            if new["fraction_over_3m"] <= 0.25:
                tags.discard("roof")
            else:
                reason += " More than a quarter of the sampled heights still differ by over 3 m."
            row["extras"].append(
                f"Survey inset median {old['median_abs_m']} → {new['median_abs_m']} m across {new['hits']} shared samples."
            )
        elif group == "homes":
            reason = "Recent townhouses reconstructed from the development plan and photographs. Survey date conflict."
            tags.add("conflict")
        elif group == "special":
            reason = "Reconstructed from evidence specific to this structure. The original roof test is unreliable here."
            tags.add("conflict")
        else:
            reason = "Retained for review. The available evidence does not establish a replacement form."
        if group != "pending":
            row["grade"] = "C"
            tags.add("changed")
            if group != "plates":
                tags -= {"generic", "unknown", "estimate", "roof"}
        else:
            tags.add("unresolved")
        row.update(
            survey=True,
            reason=reason,
            reference=ref,
            comparison=(OUT / "index.html").resolve().as_uri() + "#" + k,
            tags=sorted(tags),
        )
        entries.append(
            {
                "id": k,
                "name": name,
                "group": group,
                "view": view,
                "more": [v for v in more if v != view],
                "suspect": check["suspect"],
                "stats": stats,
                "reason": reason,
                "ref": ref,
                "cells": check["inset"]["baseline"]["hits"],
                "low": check["low"],
                "percentiles": check["percentiles"],
            }
        )
    if len(entries) != 69 or sum(e["suspect"] for e in entries) != 64:
        raise ValueError("Incomplete cohort")
    result = {"level": level, "views": views, "entries": entries}
    with (OUT / "review.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "ID",
                "Subject",
                "Original suspect",
                "Treatment",
                "View",
                "Survey samples",
                "Below 1 m",
                "Original median (m)",
                "Revised median (m)",
                "Over 3 m before",
                "Over 3 m after",
                "Decision",
                "Observations",
                "Reference",
            ]
        )
        for e in sorted(
            entries, key=lambda e: (e["group"] != "pending", e["group"], e["name"])
        ):
            fit = e["stats"] or {}
            a, b = fit.get("baseline", {}), fit.get("revised", {})
            writer.writerow(
                [
                    e["id"],
                    e["name"],
                    e["suspect"],
                    e["group"],
                    e["view"],
                    e["cells"],
                    e["low"],
                    a.get("median_abs_m"),
                    b.get("median_abs_m"),
                    a.get("over_3m"),
                    b.get("over_3m"),
                    e["reason"],
                    e["ref"]["observed"],
                    e["ref"]["url"],
                ]
            )
    body = json.dumps(result, ensure_ascii=False, allow_nan=False)
    (OUT / "comparison.json").write_text(body, encoding="utf8")
    template = Path(__file__).with_name("survey_review.html").read_text(encoding="utf8")
    (OUT / "index.html").write_text(
        template.replace("__DATA__", body.replace("<", r"\u003c")), encoding="utf8"
    )
    data["version"] = level
    data["overlays"]["survey"] = digest(SAVED / "sites.npz")
    quality.write(data, Path("runs/quality") / level)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("level")
    publish(cli.parse_args().level)
