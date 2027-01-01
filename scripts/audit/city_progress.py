"""Derive open and changed building lists from two completed city audits."""

import argparse
import csv
import re
from pathlib import Path


def records(path, column):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    indexed = {row[column]: row for row in rows}
    if not rows or len(indexed) != len(rows) or "" in indexed:
        raise ValueError(f"Missing or duplicate records in {path}")
    return indexed


def compare(root, previous, level):
    """Join by original way ID. Keep the original camera number, even at vacant plots."""
    if previous == level or not all(
        re.fullmatch(r"SurveyCityPass[0-9]+", name) for name in (previous, level)
    ):
        raise ValueError("Supply two different SurveyCityPass levels")
    dest = root / "quality" / level
    shots = root / "citypass" / level
    before = records(dest.parent / previous / "all-buildings.csv", "Building ID")
    now = records(dest / "all-buildings.csv", "Building ID")
    index = records(shots / "register.csv", "ID")
    details = records(shots / "city-pass.csv", "ID")
    if (
        before.keys() != now.keys()
        or index.keys() != now.keys()
        or not details.keys() <= now.keys()
    ):
        raise ValueError("Audits and register cover different IDs")
    opened, changed = [], []
    used = set()
    for key, entry in index.items():
        camera = entry["Number"]
        if camera in used or not re.fullmatch(r"C[0-9]{4,}", camera):
            raise ValueError(f"Invalid or duplicate camera {camera}")
        used.add(camera)
        grade = now[key]["Grade"]
        if grade != entry["Now"] or grade not in {"P", "A", "B", "C", "D", "E"}:
            raise ValueError(f"Audit and register disagree for {key}")
        old = before[key]["Grade"]
        if grade in ("B", "A", "P") and grade == old:
            continue
        scope, image = "Outside active studies", ""
        if key in details:
            item = details[key]
            png = shots / f"{camera}.png"
            if item["Camera"] != camera or item["After"] != grade or not png.is_file():
                raise ValueError(f"Check reopened view or grade for {key}")
            scope, image = item["Evidence"], png.resolve().as_uri()
        row = {
            "Camera": camera,
            "Building ID": key,
            "Previous grade": old,
            "Grade": grade,
            "Evidence scope": scope,
            **now[key],
            "Reopened view": image,
        }
        if grade in ("C", "D", "E"):
            opened.append(row)
        if old != grade:
            changed.append(row)
    header = list(
        dict.fromkeys(
            [
                "Camera",
                "Building ID",
                "Previous grade",
                "Grade",
                "Evidence scope",
                *next(iter(now.values())),
                "Reopened view",
            ]
        )
    )
    for name, rows in (("open", opened), ("changed", changed)):
        with (dest / f"{name}.csv").open("w", encoding="utf-8-sig", newline="") as fp:
            writer = csv.DictWriter(fp, header)
            writer.writeheader()
            writer.writerows(rows)
    return len(opened), len(changed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous")
    parser.add_argument("level")
    args = parser.parse_args()
    outstanding, changes = compare(Path("runs"), args.previous, args.level)
    print(f"{outstanding} open records, {changes} grade changes")
