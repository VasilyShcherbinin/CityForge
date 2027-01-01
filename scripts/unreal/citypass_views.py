"""Stable per-building views and city-wide backlog for a cumulative study."""

import csv
import json
from pathlib import Path

from area_views import area
from woolston_rows import IDS

OUT = Path("runs/citypass")
STUDY = Path("studies/city-pass")
PARENT = "SurveyOldMatch06"
EXTRA = {
    "Hexham": ([627, -296, 8], [615, -281, 10.9], 76),
    "Filey": ([562, -346, 7.45], [543, -354, 10.9], 82),
    "HighStreet": ([-950, 535, 9.38], [-935.5, 539, 12.7], 82),
    "Aerial": ([649, -422, 69], [566, -332, 7], 77),
    "Control": ([-1080.7, 609.9, 10.55], [-1065.9, 611.35, 16.24], 80),
}


def read(p):
    return json.loads(p.read_bytes())


def allowed(pin):
    rows = pin["buildings"]
    if (
        pin["level"] != PARENT
        or len(rows) != 4978
        or len(set(pin["ids"])) != 4978
        or [r["id"] for r in rows] != pin["ids"]
    ):
        raise ValueError("Parent identity")
    return {
        r["id"]: f"C{i:04}" for i, r in enumerate(rows, 1) if r["grade"] in {"C", "D"}
    }


def ledger(pin, latest, filename):
    if len(latest) != len(pin["ids"]) or set(latest) != set(pin["ids"]):
        raise ValueError("Changed population")
    with filename.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "Number",
                "ID",
                "District",
                "Street",
                "Property",
                "Before",
                "Now",
                "Open",
                "Reason",
                "Evidence",
                "View",
            ]
        )
        for i, r in enumerate(pin["buildings"], 1):
            item = latest[r["id"]]
            w.writerow(
                [
                    f"C{i:04}",
                    r["id"],
                    area(*r["xy_m"]),
                    r["street"],
                    item.get("address") or r["address"] or r["name"] or r["use"],
                    r["grade"],
                    item["grade"],
                    int(item["grade"] in {"C", "D", "E"}),
                    item["reason"],
                    (item.get("reference") or {}).get("url", ""),
                    item.get("comparison") or "",
                ]
            )


def poses(pin, notes):
    cameras = allowed(pin)
    if not notes.keys() <= cameras.keys():
        raise ValueError("Outside the open city cohort")
    for key, name in cameras.items():
        if key in notes:
            c = notes[key]
            yield {
                "name": name,
                "id": key,
                "eye": c["eye"],
                "target": c["target"],
                "fov": c["fov"],
                "size": [1400, 1100],
            }
    for name, (eye, target, fov) in EXTRA.items():
        yield {
            "name": name,
            "eye": eye,
            "target": target,
            "fov": fov,
            "size": [1600, 1000],
        }


def main():
    pin = read(OUT / "baseline.json")
    ledger(pin, {r["id"]: r for r in pin["buildings"]}, OUT / "register.csv")
    notes = {}
    for path in (
        STUDY / (name + ".json") for name in (STUDY / "active.txt").read_text().split()
    ):
        if path.stem != "review":
            chunk = read(path)
            if notes.keys() & chunk.keys():
                raise ValueError(path)
            notes.update(chunk)
    if not IDS <= notes.keys():
        raise ValueError("Incomplete quay")
    (OUT / "poses.json").write_text(json.dumps(list(poses(pin, notes)), indent=1))


if __name__ == "__main__":
    main()
