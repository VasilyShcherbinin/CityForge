"""Build the Ocean Village comparison and the full Southampton grading register."""

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

import quality
from PIL import Image
from quality import digest, read
from village_roofs import APPROACH, BASE, OUT, PLOTS, SAVED

# Architecture judgements independent of the roof screen. Keep the failed
# measurements on display, including podiums where the test is inapplicable.
REVIEW = {
    184359504: "The curved end, balcony stacks and courtyard openings identify Endeavour Court. The retained roof is high on part of the courtyard. Seven additional cells cross the 3 m threshold with the current float precision.",
    184359510: "Moresby is identifiable by its glazed shaft, projecting balcony runs and contrasting spine. The roof plate includes lower returns. Core alignment remains uncertain.",
    509291786: "Hawkins has its stepped crown, metal roof plant and glass balcony rhythm. The lower edge of the tower still differs from the survey.",
    508688901: "The hotel is identifiable by its tiered decks, curved bow, projecting roof and diagonal supports. The deck outlines disagree with the height grid along the edge.",
    509291787: "Maritimo Lounge is a glazed shop below Moresby. Upper-storey returns reach the tower, so this is a street-front judgement. The tenancy boundary and canopy are inferred.",
    410661848: "The glazed retail strip continues under Hawkins. Roof rays sample upper storeys. Grade applies to the ground-level frontage within the complex.",
    217754455: "Moorhead Court retains the stepped waterfront plan, red masonry, marina decks and fine glazed guards. The north and south wing heights remain too high. Arch and pitch details need work.",
    218461147: "Sapphire Court has its blue and white bays with projecting curved glazing. The central roof is near the surveyed height, the south edge has low returns and the north edge a step.",
}
VIEW = {
    "CaptainsGarage": [184340963],
    "Ollies": [97466152],
    "Bank": [184359514],
    "Terminus": [368690485],
    "Castle": [184354994],
    "Marsh": [185004145],
    "Ship": [368699160, 368697853],
    "CanuteEast": [185004147],
    "CanuteCorner": [184359508],
    "CanuteWest": [184354998, 184354993],
    "CanuteShops": [184354980, 509295082, 184354990],
    "CanutePlot": [185004149, 185004157],
    "BridgeTerrace": [185004165, 185004158, 185004163, 185004150, 185004160],
    "Consulate": [185004148],
    "Endeavour": [184359504],
    "TradeRoofs": [184997481, 184997487, 184997476, 184997484],
    "CanuteTrade": [185004151, 185004167],
    "AtlanticMansions": [185004156],
    "AlbertRise": [185004154, 185004153, 509285794],
    "Albert": [185004152, 185004155, 185004161, 185004166],
    "GoodsShed": [31861773],
    "Garages": [188728654],
    "ChannelEast": [217754455],
    "Sapphire": [218461147],
    "Neptune": [184356096],
    "HotelDetail": [508688901],
    "TowersWest": [184359510, 509291786],
    "NorthQuay": [509291787, 410661848],
}
NAMES = {
    97466152: "Ollie\u0027s Fun Centre (historical)",
    184359504: "Endeavour Court",
    185004148: "Consulate House",
    184359508: "Bank House",
    185004145: "The Marsh (former)",
    184354994: "Canute Castle Hotel (former)",
    185004156: "Atlantic Mansions",
    184356099: "Provincial House",
    217754455: "Moorhead Court",
    218461147: "Sapphire Court",
}


def choice(row, poses):
    n = int(row["id"].split("/")[1])
    x = sum(a[0] for a in row["outline"][0]) / len(row["outline"][0])
    y = sum(a[1] for a in row["outline"][0]) / len(row["outline"][0])

    def dist(v):
        return (x - v["target"][0]) ** 2 + (y - v["target"][1]) ** 2

    sectors = sorted([v for v in poses if v["name"].startswith("Sector")], key=dist)
    near = sorted([v for v in poses if not v["name"].startswith("Sector")], key=dist)
    main = next((name for name, ids in VIEW.items() if n in ids), None)
    for street, view in [
        ("Andes Close", "AndesRow"),
        ("Alcantara Crescent", "AlcantaraRow"),
        ("Pacific Close", "PacificRow"),
        ("Atlantic Close", "AtlanticRow"),
        ("Captains Place", "Captains"),
    ]:
        if (
            not main
            and street in (row["address"] or "")
            and row["model"] == "Terrace study"
        ):
            main = view
    return list(
        dict.fromkeys(
            ([main] if main else [])
            + [sectors[0]["name"]]
            + [v["name"] for v in near[:2]]
            + ["OceanVillage"]
        )
    )


def passing(x):
    return (
        x["hits"] >= 8
        and x["coverage"] >= 0.9
        and x["median_abs_m"] <= 2
        and x["fraction_over_3m"] <= 0.25
    )


def publish(level):
    if not re.fullmatch("SurveyVillage[A-Za-z0-9]+", level):
        raise ValueError(level)
    for file, sha in read(OUT / "inputs.json").items():
        if digest(Path(file)) != sha:
            raise ValueError("Stale survey input " + file)
    poses = read(OUT / "poses.json")
    views = {}
    for cam in poses:
        item = {"name": cam["name"]}
        for period, folder in [("before", "Survey03"), ("after", level)]:
            path = OUT / folder / (item["name"] + ".png")
            with Image.open(path) as im:
                if (
                    im.size != tuple(cam["size"])
                    or im.convert("L").getextrema()[1] < 60
                ):
                    raise ValueError(path)
            item[period] = path.relative_to(OUT).as_posix()
            item[period + "_sha256"] = digest(path)
        views[item["name"]] = item
    if len(views) != 78:
        raise ValueError("Missing cameras")
    data = read(BASE)
    core = {
        b["id"] for b in read(Path("runs/v2/glb/CityForge/report.json"))["buildings"]
    }
    roofs = read(OUT / "roofs.json")
    index = read(SAVED / "index.json")
    refs = {}
    for group in ("north", "east", "homes", "albert", "trade", "street"):
        source = read(quality.STUDY / f"marina-{group}.json")
        if set(source) != {k for k, s in index.items() if s["group"] == group}:
            raise ValueError(group)
        refs.update(source)
    if set(roofs) != set(refs) | {"way/368690485"}:
        raise ValueError("Missing evidence records")
    entries = []
    for row in data["buildings"]:
        k = row["id"]
        if k not in core | APPROACH:
            continue
        n = int(k.split("/")[1])
        old = row["grade"]
        info = index.get(k, {})
        site = k in PLOTS
        ref = refs.get(k, row["reference"]) or {}
        tag = set(row["tags"]) | {"comparison", "villageSite" if site else "village"}
        if n in NAMES:
            row["name"] = NAMES[n]
        if ref.get("url"):
            tag.add("reference")
        fit = None
        group = "Historic plot" if site else "Prior study"
        if k in roofs:
            if old != "C":
                raise ValueError(k)
            sample = roofs[k]
            info = {**info, "original": sample["original"]}
            narrow = sample["inset"]["hits"] < 8
            fit = sample["narrow"] if narrow else sample["inset"]
            grade = "C"
            group = "Follow-up"
            reason = "No confirmed photograph of this building or a matching group. Geometry improved, identity remains uncertain."
            if ref.get("guided") and ref.get("url") and ref.get("observed"):
                if passing(fit):
                    grade = "B"
                    group = "Roof and reference"
                    reason = "Photo-guided study with a matching survey profile."
                    if ref.get("scope") == "aerial" or "Aerial only" in ref.get(
                        "unknown", ""
                    ):
                        reason = "Aerial reference and measured roof support the shape. Street details are inferred."
                        group = "Aerial reference"
                        tag.add("villageAir")
                    if narrow:
                        reason = "Photo-guided row. A 0.35 m inset and the full footprint both passed after seven original hits."
                        if not passing(sample["full"]):
                            raise ValueError(k)
                elif n in REVIEW:
                    grade = "B"
                    group = "Visual judgement"
                    reason = REVIEW[n]
                    tag.update(["villageReview", "roof"])
                else:
                    reason = "Roof conflict still requires review."
            if grade == "C":
                tag.add("villagePending")
            else:
                tag.difference_update(("generic", "sparse"))
                if passing(fit):
                    tag.difference_update(("roof", "conflict"))
            row.update(grade=grade, reason=reason)
            row["extras"].append(
                f"Ocean Village • {group}. {fit['hits']} of {fit['cells']} hits, median difference {fit['median_abs_m']:.2f} m, {fit['over_3m']} over 3 m. "
                + (
                    "Replacement."
                    if info.get("replace")
                    else "Original footprint retained."
                )
            )
        cameras = choice(row, poses)
        assert all(a in views for a in cameras)
        row.update(
            tags=sorted(tag),
            comparison="../../village/index.html#" + k,
            reference=ref,
            village=dict(parent=old, category=group, fit=fit, **info),
        )
        entries.append(
            {
                "id": k,
                "name": row["name"] or row["address"] or row["street"] or k,
                "old": old,
                "grade": row["grade"],
                "group": group,
                "reason": row["reason"],
                "ref": ref,
                "fit": fit,
                "cameras": cameras,
                "area": "Marina" if k in core else "Approach",
            }
        )
    if len(entries) != 326 or len(index) != 288:
        raise ValueError("Invalid scope")
    with (OUT / "review.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "ID",
                "Name",
                "Area",
                "Before",
                "After",
                "Assessment",
                "Reason",
                "Hits",
                "Median (m)",
                "Over 3 m",
                "Reference",
                "Limitations",
                "Area view",
            ]
        )
        for a in entries:
            t = a["fit"] or {}
            w.writerow(
                [
                    a["id"],
                    a["name"],
                    a["area"],
                    a["old"],
                    a["grade"],
                    a["group"],
                    a["reason"],
                    t.get("hits"),
                    t.get("median_abs_m"),
                    t.get("over_3m"),
                    a["ref"].get("url"),
                    a["ref"].get("unknown"),
                    a["cameras"][0],
                ]
            )
    body = json.dumps(
        {"level": level, "entries": entries, "views": list(views.values())},
        ensure_ascii=False,
        allow_nan=False,
    )
    (OUT / "comparison.json").write_text(body, encoding="utf8")
    template = (
        Path(__file__).with_name("village_review.html").read_text(encoding="utf8")
    )
    (OUT / "index.html").write_text(
        template.replace("__DATA__", body.replace("<", r"\u003c")), encoding="utf8"
    )
    data["version"] = level
    data["overlays"]["village"] = digest(OUT / "comparison.json")
    quality.write(data, Path("runs/quality") / level)
    print(Counter(e["group"] for e in entries), Counter(e["grade"] for e in entries))
    print("Open", [(e["id"], e["name"]) for e in entries if e["group"] == "Follow-up"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("level")
    publish(parser.parse_args().level)
