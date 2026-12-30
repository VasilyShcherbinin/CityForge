"""Canute Road and Ocean Village evidence packs. Run from the repository root."""

import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path

import facade_compare
import quality
from photo_pose import check_eyes, photograph, solve, verify
from quality import STUDY, digest, read
from roof_compare import SOURCE

OUT = Path("runs/quay")
WEST = "way/96921758"
EAST = "way/185004157"
ANNEX = "way/185004149"
HOTEL = "way/508688901"
TOWER = "way/184359510"
HAWKINS = "way/509291786"
BASE = "Empress03"


def prepare(fetch):
    OUT.mkdir(exist_ok=True, parents=True)
    cameras = []
    for slug in ["pilgrim", "harbour", "tower"]:
        pack = read(STUDY / (slug + "-poses.json"))
        for ref in pack.get("references", []):
            verify(ref, OUT, fetch)
            cam = solve(ref, pack["datum"])
            if cam["rmse_px"] > ref["size"][0] * 0.05:
                raise ValueError(cam)
            cam.update(
                photo=Path(ref["url"]).name,
                credit=ref.get("credit", pack["credit"]),
                url=ref.get("page", pack["page"]),
                sha256=ref["sha256"],
            )
            cameras.append(cam)
        for cam in pack["survey"]:
            if cam.get("photo"):
                local = OUT / cam["photo"]
                if not local.exists() and cam["photo"] == "moresby.jpg":
                    shutil.copyfile(STUDY / "photos/west/moresby.jpg", local)
                if not local.exists() and fetch:
                    body = photograph(cam["download"])
                    if hashlib.sha256(body).hexdigest() != cam["sha256"]:
                        raise ValueError("Check the new source image before reuse")
                    local.write_bytes(body)
                if digest(local) != cam["sha256"]:
                    raise ValueError(local)
            cameras.append(cam)
    if len({c["name"] for c in cameras}) != len(cameras):
        raise ValueError("Duplicate camera names")
    report = read(Path("runs/v2/glb/CityForge/report.json"))
    check_eyes(cameras, report["buildings"] + report["extension"])
    (OUT / "poses.json").write_text(json.dumps(cameras, indent=2))
    print("Cameras", [(c["name"], c.get("rmse_px")) for c in cameras])


def annotate(cam, item):
    name = cam["name"]
    if name.startswith("Hotel"):
        subject = "Southampton Harbour Hotel"
        key = HOTEL
        note = "The balcony details and deck furniture follow the architect’s photographs. The existing envelope is unchanged. Stair positions remain approximate."
    elif name.startswith(("Tower", "Moresby")):
        subject = "Admirals Quay · Moresby and Hawkins"
        key = HAWKINS if name == "TowerCrowns" else TOWER
        note = "Compare glazing, ribs and roof edges. The brown core still appears offset in the basin view. The arrangement of vents and maintenance rails is inferred."
    elif name in ("CanuteEast", "EastAbove"):
        subject = "Canute Road · enclosed plot"
        key = EAST if name == "CanuteEast" else ANNEX
        note = "2018–19 street photographs and the archived surface survey support a hoarded plot. Panel details and the yard are inferred. Present occupancy is unverified. No roof statistic applies."
    else:
        subject = "Pilgrim House · Canute Road"
        key = WEST
        note = "The street and west elevations follow two photographs. The rear is inferred. The roof test uses the same LiDAR data that guided the model. Photo controls are approximate."
    item.update(id=key, subject=subject, notes=note)
    if cam.get("photo"):
        if digest(OUT / cam["photo"]) != cam["sha256"]:
            raise ValueError(name)
        item.update(
            photo=cam["photo"],
            credit=cam["credit"],
            url=cam["url"],
            camera_rmse=cam.get("rmse_px"),
        )


def compare(level):
    if not re.fullmatch(r"Quay[A-Za-z0-9]*", level):
        raise ValueError(level)
    saved = Path("unreal/CityForge/Saved/Quay")
    facade_compare.build(
        STUDY / "pilgrim-poses.json", OUT, saved / "pilgrim.npz", level, BASE, annotate
    )
    data = quality.build(SOURCE, True)
    quality.apply_revision(data, Path("runs/empress"))
    if data["version"] != BASE:
        raise ValueError(BASE)
    data["overlays"]["empress"] = data["overlays"]["revision"]
    quality.apply_revision(data, OUT)
    data["overlays"]["quay"] = digest(saved / "manifest.json")
    rows = {row["id"]: row for row in data["buildings"]}
    rows[WEST]["name"] = "Pilgrim House"
    views = {v["name"]: v for v in read(OUT / "comparison.json")["views"]}
    for key, name in [
        (WEST, "Pilgrim"),
        (EAST, "CanuteEast"),
        (ANNEX, "EastAbove"),
        (HOTEL, "HotelBasin"),
        (TOWER, "MoresbyBasin"),
        (HAWKINS, "TowerCrowns"),
    ]:
        row = rows[key]
        view = views[name]
        row.update(
            quay=True, comparison=(OUT.resolve() / "index.html").as_uri() + "#" + name
        )
        row["tags"] = sorted(set(row["tags"]) | {"reference", "comparison", "changed"})
        row["extras"].append(view["notes"])
        if key in (EAST, ANNEX):
            row.update(
                name="Canute Road · enclosed plot"
                + (" (rear)" if key == ANNEX else ""),
                grade="C",
                reason="Historical footprint. No roof supported in the survey period. Check current use.",
                reference={
                    "title": "Frog and Frigate · dated street photographs",
                    "url": "https://www.pubsgalore.co.uk/pubpictures/68483/",
                    "observed": view["notes"],
                },
            )
            row["tags"] = [
                t for t in row["tags"] if t not in ("roof", "conflict", "generic")
            ]
        elif key != WEST:
            photo = views["TowersWest"] if key == HAWKINS else view
            row["reference"] = {
                "title": photo["credit"],
                "url": photo["url"],
                "observed": view["notes"],
            }
    quality.write(data, Path("runs/quality") / level)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--compare")
    args = parser.parse_args()
    if args.compare:
        compare(args.compare)
    else:
        prepare(args.fetch)
