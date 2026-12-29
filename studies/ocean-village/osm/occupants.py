"""Extract one-to-one public OSM point labels for unresolved footprints.

Run PYTHONPATH=runs/ealibs .venv/bin/python studies/ocean-village/osm/occupants.py
using the pre-occupant runs/all/final/report.json and the OSM extracts and
OSTN15 projection grid described in README.md. © OpenStreetMap contributors,
ODbL 1.0. A mapped tenant does not establish the whole building's use.
"""

import json
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

import pyproj
import shapely as sh

HERE = Path(__file__).resolve().parent
RUNS = HERE.parents[2] / "runs"
USES = ("amenity", "shop", "office", "craft", "tourism", "healthcare", "leisure")


def candidates():
    points = {}
    for area in ("centre", "west", "extended"):
        for n in ET.parse(RUNS / f"{area}.osm").iter("node"):
            key = "node/" + n.get("id")
            version = int(n.get("version"))
            if key in points and version <= points[key][0]:
                continue
            tags = {t.get("k"): t.get("v") for t in n.findall("tag")}
            points[key] = version, float(n.get("lon")), float(n.get("lat")), tags
    pyproj.datadir.append_data_dir(str(RUNS))
    proj = pyproj.Transformer.from_crs(4326, 27700, always_xy=True)
    for key, (_, x, y, tags) in points.items():
        if any(k in tags for k in (*USES, "name", "addr:housenumber")):
            yield key, sh.Point(*proj.transform(x, y)), tags
    if "OSTN15" not in proj.get_last_used_operation().definition:
        raise ValueError("Missing OSTN15 grid in runs/")


def locate():
    report = json.loads((RUNS / "all/final/report.json").read_text())
    checks = json.loads((HERE.parent / "photos/results.json").read_text())["checks"]
    ids = {r["id"] for r in report["extension"] if r["evidence"] == "Unresolved use"}
    ids.update(k for k, c in checks.items() if c["evidence"] == "Unresolved exterior")
    features = {}
    for area in ("itchen", "ocean"):
        for f in json.loads((HERE / f"{area}.geojson").read_text())["features"]:
            if f["properties"].get("building"):
                features[f["id"]] = f
    if len(ids) != 877 or not ids.issubset(features):
        raise ValueError("Expected the original 862 extension and 15 marina candidates")
    shapes = [sh.geometry.shape(f["geometry"]) for f in features.values()]
    keys = list(features)
    tree = sh.STRtree(shapes)
    grouped = defaultdict(list)
    for key, point, tags in candidates():
        matches = tree.query(point, predicate="intersects")
        for i in matches:
            if keys[i] in ids:
                depth = point.distance(shapes[i].boundary) if len(matches) == 1 else 0
                grouped[keys[i]].append((key, tags, depth))
    return features, grouped


def extract():
    features, grouped = locate()
    extra = json.loads((HERE / "exterior.json").read_text())
    names = Counter(
        t["name"].casefold()
        for group in grouped.values()
        for _, t, _ in group
        if t.get("name")
    )
    occupants = {}
    skipped = Counter()
    for key, group in sorted(grouped.items()):
        # Reject any additional address, name or amenity, even on the perimeter.
        if len(group) != 1:
            skipped["multiple labels"] += 1
            continue
        node, tags, depth = group[0]
        if depth < 1:
            skipped["boundary or overlap"] += 1
            continue
        parent = features[key]["properties"] | extra.get(key, {})
        if any(
            tags[k].casefold() != parent[k].casefold()
            for k in ("name", "addr:housenumber", "addr:street", *USES)
            if k in parent and k in tags
        ) or any(k in parent and k not in tags for k in USES):
            skipped["conflicting footprint"] += 1
            continue
        use = {k: tags[k] for k in USES if tags.get(k)}
        if (
            not use
            or any(
                v in ("no", "vacant", "disused", "private", "closed")
                for v in use.values()
            )
            or tags.get("access") in ("private", "no")
        ):
            skipped["no active public use"] += 1
            continue
        name = tags.get("name", "")
        if names[name.casefold()] > 1 or (
            not name and tags.get("amenity") != "toilets"
        ):
            skipped["ambiguous name"] += 1
            continue
        # Retain the mapped business category only for a personal-name salon.
        if name and key != "way/153481053":
            use["name"] = name
        occupants[key] = {"id": node, **use}
    print(len(grouped), "footprints with labels", dict(skipped))
    print(
        len(occupants),
        "accepted",
        Counter(next(k for k in USES if k in t) for t in occupants.values()),
    )
    return occupants


if __name__ == "__main__":
    output = json.dumps(extract(), ensure_ascii=False, indent=2)
    (HERE / "occupants.json").write_text(output + "\n", encoding="utf-8")
