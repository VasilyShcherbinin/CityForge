"""Select existing CityForge audit records without modifying the map or grades."""

import argparse
import hashlib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

import shapely as sh

ROOT = Path.cwd()
if not (ROOT / "scripts/unreal/area_views.py").is_file():
    raise SystemExit("Run from the CityForge repository root with the project Python.")
sys.path.insert(0, str(ROOT / "scripts/unreal"))
from area_views import AREAS, area

REGISTERS = {"OceanVillage": "village", "CityCentre": "centre"}
ALIASES = {"stmarys": "Mary"}
GRADES = {"E", "D", "C", "B", "P", "A"}


def normalize(name):
    return re.sub("[^a-z0-9]", "", name.lower())


def audit(level):
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", level):
        raise ValueError("Use a level name under runs/quality")
    path = ROOT / "runs/quality" / level / "audit.json"
    raw = path.read_bytes()
    data = json.loads(raw)
    if data["version"] != level:
        raise ValueError(f"Audit version mismatch in {path}")
    rows = data["buildings"]
    index = {r["id"]: r for r in rows}
    if (
        not index
        or len(index) != len(rows)
        or any(r["grade"] not in GRADES for r in rows)
    ):
        raise ValueError("Empty register, duplicate ID or unknown grade")
    return index, hashlib.sha256(raw).hexdigest()


def centroid(row):
    rings = row["outline"]
    p = sh.Polygon(rings[0], rings[1:]).centroid
    if p.is_empty or not math.isfinite(p.x + p.y):
        raise ValueError(row["id"])
    return p.x, p.y


def district(name):
    lookup = {normalize(n): n for n in [*AREAS, *REGISTERS]}
    key = normalize(name)
    if key not in lookup and key not in ALIASES:
        raise ValueError("Unknown area. Use --list for district names.")
    return lookup.get(key) or ALIASES[key]


def select(rows, coords, args):
    if args.area is not None:
        name = district(args.area)
        if name in REGISTERS:
            return [i for i, r in rows.items() if REGISTERS[name] in r["tags"]]
        return [i for i, p in coords.items() if area(*p) == name]
    if args.bounds:
        w, s, e, n = args.bounds
        if not (all(map(math.isfinite, args.bounds)) and w < e and s < n):
            raise ValueError("Expected west south east north in local metres")
        return [i for i, (x, y) in coords.items() if w <= x < e and s <= y < n]
    if args.street is not None:
        if not args.street.strip():
            raise ValueError("Supply a street name")
        return [
            i
            for i, r in rows.items()
            if (r["street"] or "").casefold() == args.street.strip().casefold()
        ]
    unknown = set(args.ids) - rows.keys()
    if unknown:
        raise ValueError(f"Unknown OSM IDs {sorted(unknown)}")
    return list(dict.fromkeys(args.ids))


def counts(rows, ids):
    grades = Counter(rows[i]["grade"] for i in ids)
    return f"{len(ids):4d} IDs  " + " ".join(
        f"{g}={grades[g]}" for g in "APBCDE" if grades[g]
    )


def priority(row):
    tags = set(row["tags"])
    return (
        row["grade"] not in ("D", "E"),
        not bool(row["name"]),
        not bool(tags & {"roof", "conflict", "unresolved", "unknown"}),
        row["grade"] in ("A", "P"),
        -(row["area"] or 0),
        row["id"],
    )


def verify(path, level, rows):
    pin = json.loads(path.read_bytes())
    prior, sha = audit(pin["level"])
    ids = pin["ids"]
    if (
        sha != pin["audit_sha256"]
        or not ids
        or len(set(ids)) != len(ids)
        or not set(ids) <= prior.keys()
    ):
        raise ValueError("Parent changed or invalid scope")
    if pin["sequence_sha256"] != sequence(ids):
        raise ValueError("Pinned sequence changed")
    if prior.keys() != rows.keys():
        raise ValueError("Audit population changed. Reconcile IDs first.")
    changed = {i for i in rows if prior[i] != rows[i]}
    outside = changed - set(ids)
    if outside:
        raise ValueError(
            f"{len(outside)} out-of-scope changes including {sorted(outside)[:5]}"
        )
    print(pin["level"], counts(prior, ids))
    print(level, counts(rows, ids))
    print(
        f"{len(changed)} selected records changed, {len(rows) - len(ids)} outside unchanged"
    )
    for i in ids:
        if rows[i]["grade"] != prior[i]["grade"]:
            print(i, prior[i]["grade"], "->", rows[i]["grade"])


def sequence(ids):
    return hashlib.sha256("\n".join(ids).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--level",
        required=True,
        help="Existing audit directory and version under runs/quality",
    )
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--list", action="store_true")
    choice.add_argument("--area")
    choice.add_argument(
        "--street", help="Exact audit street name, independent of district"
    )
    choice.add_argument(
        "--bounds", type=float, nargs=4, metavar=("WEST", "SOUTH", "EAST", "NORTH")
    )
    choice.add_argument("--ids", nargs="+", help="Exact way/... or relation/... IDs")
    choice.add_argument(
        "--verify",
        type=Path,
        help="Check a later audit against a pinned JSON selection",
    )
    parser.add_argument(
        "--out", type=Path, help="Create a new JSON selection without overwriting"
    )
    args = parser.parse_args()
    if args.out and (args.list or args.verify or args.out.suffix.lower() != ".json"):
        parser.error("--out takes a new .json file and a selection")
    rows, sha = audit(args.level)
    if args.verify:
        verify(args.verify, args.level, rows)
        return
    coords = {i: centroid(row) for i, row in rows.items()}
    if args.list:
        print("Geographic groups by footprint centroid")
        for name, desc in AREAS.items():
            ids = [i for i, p in coords.items() if area(*p) == name]
            print(f"{name:14}", counts(rows, ids), desc)
        print("Separate study registers, overlapping the geographic groups")
        for name, tag in REGISTERS.items():
            print(
                f"{name:14}",
                counts(rows, [i for i, r in rows.items() if tag in r["tags"]]),
            )
        return
    ids = select(rows, coords, args)
    if not ids:
        raise ValueError(
            "No records selected. Check coverage, spelling and local coordinates."
        )
    ids.sort(key=lambda i: (coords[i][1], coords[i][0], i))
    queue = sorted(ids, key=lambda i: priority(rows[i]))
    print(args.level, counts(rows, ids))
    print("Inspection candidates, ordered separately from the stable ID list")
    for i in queue[:10]:
        r = rows[i]
        print(
            i,
            r["grade"],
            r["name"] or r["address"] or r["street"] or "-",
            ", ".join(r["flags"]),
        )
    if args.out:
        spec = {
            k: v
            for k, v in vars(args).items()
            if k in {"area", "bounds", "ids", "street"} and v
        }
        data = {
            "level": args.level,
            "audit_sha256": sha,
            "selection": spec,
            "sequence_sha256": sequence(ids),
            "ids": ids,
            "queue": queue,
            "buildings": [dict(rows[i], xy_m=coords[i]) for i in ids],
        }
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x", encoding="utf8") as f:
            json.dump(data, f, indent=2, allow_nan=False)
        print(args.out)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(str(exc))
