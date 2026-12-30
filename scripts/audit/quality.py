"""Build a local, evidence-linked Southampton screening map from the v2 release."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np
import shapely as sh
import trimesh

from cityforge.ocean.terminus import IDS as TERMINUS

if __package__:
    from .ground import check as ground_check
else:
    from ground import check as ground_check

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "studies/ocean-village"
PHOTOS = STUDY / "photos"
SAVED = ROOT / "unreal/CityForge/Saved"
UNION = "way/184359502"
REPORT = "06d7bb8ff83646a7e9b389c7b470a7977142f2317a6c79a40098b06bf259cf71"
PORT = "way/367779305"
CAMERAS = {
    UNION: "UnionCastle",
    PORT: "Portcullis",
    "way/508688901": "Hotel",
    "way/31861783": "SolentSky",
    "way/184120201": "Tudor",
    "relation/7299940": "StadiumEast",
    "relation/2848473": "SouthWestern",
    "way/66084295": "PearTree",
    "way/185281223": "StMarys",
    "way/1314700029": "Wyndham",
    "way/183445904": "Terminus",
    "way/815054449": "Victoria",
    "way/815018153": "Victoria",
}


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def index(rows, expected):
    result = {row["id"]: row for row in rows}
    if len(rows) != len(result):
        raise ValueError("Duplicate building IDs")
    if set(result) != expected:
        raise ValueError(
            f"Footprint register mismatch: {sorted(expected ^ set(result))[:10]}"
        )
    return result


def inventory(features):
    # The release land test excludes the floating ship Calshot.
    water = sh.union_all(
        [
            sh.geometry.shape(f["geometry"])
            for f in features
            if f["properties"].get("natural") == "water"
        ]
    )
    land = sh.box(440720, 110380, 444160, 112440).difference(water)
    return {
        f["id"]
        for f in features
        if f["properties"].get("building")
        and land.contains(sh.geometry.shape(f["geometry"]).centroid)
    }


def geometry(scene, row):
    """Check actual v2 vertices in the reported half-open ranges, excluding foundations."""
    parts = []
    for name, (start, end) in row["faces"].items():
        if name == "Foundations":
            continue
        mesh = scene.geometry[name]
        if not 0 <= start <= end <= len(mesh.faces):
            raise ValueError(f"Invalid triangle interval for {row['id']} in {name}")
        if end > start:
            parts.append(mesh.vertices[mesh.faces[start:end]].reshape(-1, 3))
    if not parts:
        return 0, False
    xyz = np.concatenate(parts)
    if not np.isfinite(xyz).all():
        raise ValueError(f"Non-finite coordinates for {row['id']}")
    xy = xyz[:, (0, 2)] * [1, -1]
    ring = np.asarray(row["outline"][0])
    overlaps = (xy.min(0) <= ring.max(0)).all() and (xy.max(0) >= ring.min(0)).all()
    return len(xyz) // 3, bool(overlaps and np.ptp(xyz[:, 1]) > 0.01)


def references():
    refs = {}
    checks = read(PHOTOS / "results.json")["checks"]
    for key, item in checks.items():
        if item["evidence"] == "Building photograph" and item.get("photo"):
            photo = item["photo"]
            visual = item.get("visual", {})
            refs[key] = {
                "url": photo["url"],
                "title": photo["title"],
                "observed": visual.get("finding", photo.get("note", "")),
                "unknown": visual.get("action", ""),
                "guided": bool(visual),
            }
    for key, item in read(PHOTOS / "city/checks.json").items():
        data = read(PHOTOS / item["source"])[key]
        refs[key] = dict(data, guided=True)
    for file in ["tour", "city-tour"]:
        for item in read(PHOTOS / f"{file}.json").values():
            refs.setdefault(
                item["id"],
                {
                    "title": item["title"],
                    "url": item.get("url"),
                    "observed": item["note"],
                    "guided": checks.get(item["id"], {}).get("evidence")
                    == "Building photograph",
                },
            )
    refs["way/218461028"] = {
        "title": "Ocean Village Innovation Centre · operator photograph",
        "url": "https://www.oceanvillage-ic.co.uk/wp-content/uploads/2026/07/1799-14-1536x1024.jpg",
        "observed": "The mapped corner uses straight segments where the reference has a curved balcony. Check the inner wing against newer mapping.",
        "guided": True,
    }
    for key in TERMINUS:
        refs.setdefault(
            key,
            {
                "title": "Terminus Terrace study",
                "guided": True,
                "observed": "Street study with repeated and extrapolated bays.",
                "url": (STUDY / "terminus.md").as_uri(),
            },
        )
    refs[PORT] = {
        "title": "Platform Road photograph",
        "guided": True,
        "observed": "The four-storey conversion uses a frontal reference. Rear details are uncertain.",
        "url": "https://www.rightmove.co.uk/properties/95693115",
    }
    return refs


def classify(row, count, aligned, guided, drive=False):
    """Return a screening grade, a reason and independent follow-up filters."""
    fit = row["fit"]
    hits, cells = fit["hits"], fit["cells"]
    if not 0 <= fit["large"] <= hits <= cells:
        raise ValueError(f"Impossible sample counts for {row['id']}")
    reliable = hits >= 8 and hits >= 0.9 * cells and fit["median"] is not None
    tags = []
    if not reliable:
        tags.append("sparse")
    if hits and fit["large"] > 0.25 * hits:
        tags.append("roof")
    if row["source"] in ("estimated podium", "assumed"):
        tags.append("estimate")
    if row.get("evidence", "").startswith("Unresolved"):
        tags.append("unknown")
    if not row["clear"]:
        tags.append("blocked")
    if not count:
        return "E", "No non-foundation triangles in the v2 index.", tags
    if not aligned:
        return "D", "Check the indexed mesh extent and footprint alignment.", tags
    if row["id"] == UNION:
        if drive:
            return (
                "B",
                "Union Castle House replaces the incorrect v2 apartment block in CityDetail.",
                tags,
            )
        return (
            "D",
            "Documented v2 misidentification. Union Castle House was modelled as apartments.",
            tags,
        )
    # Large errors for podium units, newer towers and authored studies need context.
    if reliable and fit["median"] > 3:
        if (
            row["source"] not in {"EA median", "EA ridge fit", "assumed", "DSM-DTM p90"}
            or guided
            or row.get("evidence") == "Individual study"
        ):
            tags.append("conflict")
            return (
                "C",
                "Resolve date, podium or design evidence before judging this roof.",
                tags,
            )
        return (
            "D",
            "Median roof difference above 3 m. Check dates and overlapping buildings.",
            tags,
        )
    if guided and reliable and "roof" not in tags and fit["median"] <= 2:
        return (
            "B",
            "Photo-guided design with a consistent roof fit. Verify the visible elevations.",
            tags,
        )
    if "roof" in tags:
        return "C", "More than a quarter of roof hits differ by over 3 m.", tags
    if not reliable:
        return "C", "Too few roof hits or incomplete coverage.", tags
    if "unknown" in tags:
        return (
            "C",
            "Use or exterior unresolved. Check the building identity first.",
            tags,
        )
    return "C", "Façade fidelity still needs a visual check.", tags


def basemap(features, origin):
    water, roads = [], []
    for f in features:
        t, g = f["properties"], f["geometry"]
        if t.get("natural") == "water" and g["type"] == "Polygon":
            water.append(
                [(np.asarray(r) - origin).round(1).tolist() for r in g["coordinates"]]
            )
        if g["type"] == "LineString" and t.get("highway") in {
            "trunk",
            "primary",
            "secondary",
            "tertiary",
            "unclassified",
            "residential",
            "living_street",
            "service",
            "pedestrian",
            "primary_link",
            "trunk_link",
        }:
            roads.append(
                [
                    (np.asarray(g["coordinates"]) - origin).round(1).tolist(),
                    t.get("name", ""),
                    t["highway"],
                ]
            )
    return {"water": water, "roads": roads}


def build(source, drive):
    report_path, model = source / "report.json", source / "model.glb"
    report = read(report_path)
    if digest(report_path) != REPORT or digest(model) != report["glb_sha256"]:
        raise ValueError("Expected the unmodified Southampton v2 GLB and report")
    features = read(STUDY / "osm/itchen.geojson")["features"]
    rows = index(report["buildings"] + report["extension"], inventory(features))
    scene = trimesh.load_scene(model, process=False)
    if sum(len(m.faces) for m in scene.geometry.values()) != report["triangles"]:
        raise ValueError("Triangle count mismatch")
    refs = references()
    ground = ground_check(report)
    overlay = {}
    fronts, relief = {}, {}
    if drive:
        for file in [
            "Frontages/manifest.json",
            "Urban/relief.json",
            "UnionBase/manifest.json",
            "Union/manifest.json",
        ]:
            overlay[file] = digest(SAVED / file)
        manifest = read(SAVED / "Frontages/manifest.json")
        base = read(SAVED / "UnionBase/manifest.json")
        fronts, relief = manifest["buildings"], read(SAVED / "Urban/relief.json")
        if (
            manifest["model"] != report["glb_sha256"]
            or base["model"] != manifest["model"]
            or base["id"] != UNION
            or not (set(fronts) | set(relief)) <= rows.keys()
        ):
            raise ValueError("Mismatched CityDetail inputs")
    out = []
    for key, row in rows.items():
        count, aligned = geometry(scene, row)
        ref = refs.get(key)
        extras = []
        if key == UNION:
            ref = {
                "title": "Historic England · Former Custom House",
                "guided": True,
                "url": "https://historicengland.org.uk/listing/the-list/list-entry/1092067",
                "observed": "The release roof statistics below apply to the original envelope.",
            }
            if drive:
                extras.append(
                    "Bespoke Union Castle House. Revised full-footprint median 0.26 m across 804 cells."
                )
        if key in fronts:
            extras.append(
                f"Inferred joinery including {fronts[key]['window']} windows."
            )
        if key in relief:
            extras.append(
                f"{len(relief[key])} inferred roof volumes. Inset measurements predate this work."
            )
        grade, reason, tags = classify(
            row, count, aligned, ref and ref["guided"], drive
        )
        if ref:
            tags.append("reference")
        if extras:
            tags.append("changed")
        camera = CAMERAS.get(key)
        if (
            drive
            and camera
            and all(
                (SAVED / "Review" / stage / f"{camera}.png").is_file()
                for stage in ["StreetLife", "CityDetail"]
            )
        ):
            tags.append("comparison")
            data_url = (ROOT / "docs/unreal-review.html").as_uri() + "#detail/" + camera
        else:
            data_url = None
        edge = ground[key]["street"] - row.get("street_lift", 0)
        if abs(edge) > 1:
            tags.append("edge")
        if row.get("street_lift"):
            tags.append("lift")
        if (
            row.get("evidence") != "Individual study"
            and not ref
            and row.get("evidence")
        ):
            tags.append("generic")
        shape = sh.Polygon(row["outline"][0], row["outline"][1:])
        if shape.distance(sh.Point(-472, 175.05)) <= 300:
            tags.append("start")
        data = {
            k: row.get(k)
            for k in [
                "id",
                "name",
                "address",
                "street",
                "use",
                "model",
                "source",
                "height",
                "fit",
                "flags",
                "outline",
                "lat",
                "lon",
                "heading",
            ]
        }
        if key == UNION:
            data.update(name="Union Castle House", address="100 Canute Road")
        out.append(
            dict(
                data,
                grade=grade,
                reason=reason,
                tags=tags,
                triangles=count,
                area=round(shape.area),
                reference=ref,
                comparison=data_url,
                extras=extras,
                edge=round(edge, 2),
                lift=row.get("street_lift", 0),
                evidence=row.get("evidence", "Marina study"),
            )
        )
    return dict(
        buildings=out,
        **basemap(features, report["origin_bng"]),
        model=report["glb_sha256"],
        report=REPORT,
        overlays=overlay,
        version="CityDetail / Drive" if drive else "Southampton v2",
        bounds=report["bounds"],
        viewer=(ROOT / "runs/v2/CityForge/index.html").as_uri()
        if (ROOT / "runs/v2/CityForge/index.html").exists()
        else None,
    )


def apply_revision(data, folder):
    """Publish a separate audited drive revision. Preserve all historical fit data."""
    result = read(folder / "comparison.json")
    roof = read(folder / "roof.json")
    if (
        not data["overlays"]
        or result["geometry"] != roof["revised_sha256"]
        or roof["id"] != result["id"]
        or roof["glb_sha256"] != data["model"]
        or not (folder / "index.html").is_file()
    ):
        raise ValueError("Wrong model or incomplete comparison")
    (row,) = [r for r in data["buildings"] if r["id"] == result["id"]]
    for view in result["views"]:
        for key in ("before", "after"):
            if digest(folder / view[key]) != view[key + "_sha256"]:
                raise ValueError("Capture changed since comparison")
    traces = [v["skyline"] for v in result["views"] if "skyline" in v]
    photos = [v for v in result["views"] if "photo" in v]
    revised = roof["inset"]["revised"]
    original = row["grade"]
    if (
        not traces
        or len({v["photo"] for v in photos}) < 2
        or (revised["coverage"] or 0) < 0.9
        or revised["median_abs_m"] > 2
        or revised["fraction_over_3m"] > 0.25
        or any(t["after"]["median_px"] >= t["before"]["median_px"] for t in traces)
    ):
        raise ValueError("Revision needs further inspection before regrading")
    data["overlays"]["revision"] = result["geometry"]
    data["version"] = result["level"]
    row.update(
        grade="B",
        reason=f"Rebuilt from two street photographs and LiDAR. Previously {original}. Check the unobserved elevations.",
        comparison=(folder.resolve() / "index.html").as_uri(),
        reference={
            "title": photos[0]["credit"],
            "url": photos[0]["url"],
            "observed": "Reference photos guided the reconstruction. Original v2 measurements are retained below.",
        },
        extras=[
            f"Revised median roof error {revised['median_abs_m']} m. {revised['over_3m']} of {revised['hits']} hits differ by more than 3 m."
        ],
        revision=result["metrics"],
    )
    row["tags"] = sorted(
        (
            set(row["tags"])
            - {"generic", "unknown", "roof", "conflict", "sparse", "estimate"}
        )
        | {"reference", "comparison", "changed"}
    )


def write(data, output):
    output.mkdir(parents=True, exist_ok=True)
    rows = data["buildings"]
    payload = json.dumps(
        data, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    )
    template = Path(__file__).with_name("quality.html").read_text(encoding="utf8")
    template = template.replace(
        "__APP__", Path(__file__).with_name("quality.js").read_text(encoding="utf8")
    )
    (output / "index.html").write_text(
        template.replace("__DATA__", payload.replace("<", r"\u003c")), encoding="utf8"
    )
    (output / "audit.json").write_text(payload, encoding="utf8")
    with (output / "buildings.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        keys = [
            "id",
            "grade",
            "reason",
            "name",
            "address",
            "street",
            "model",
            "evidence",
            "triangles",
            "edge",
        ]
        writer.writerow(
            [
                *keys,
                "median_m",
                "hits",
                "cells",
                "large",
                "tags",
                "flags",
                "changes",
                "reference",
                "revised_odn_median_m",
                "revised_over_3m",
            ]
        )
        for row in rows:
            writer.writerow(
                [
                    *[row[k] for k in keys],
                    *[row["fit"][k] for k in ("median", "hits", "cells", "large")],
                    "|".join(row["tags"]),
                    "|".join(row["flags"]),
                    " ".join(row["extras"]),
                    (row["reference"] or {}).get("url"),
                    row.get("revision", {}).get("revised", {}).get("median_abs_m"),
                    row.get("revision", {}).get("revised", {}).get("over_3m"),
                ]
            )
    print(data["version"], len(rows), Counter(r["grade"] for r in rows))
    print(Counter(t for r in rows for t in r["tags"]))
    print(output.resolve() / "index.html")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "runs/v2/glb/CityForge")
    parser.add_argument("--drive", action="store_true")
    parser.add_argument("--revision", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = build(args.source, args.drive)
    name = "drive" if args.drive else "v2"
    if args.revision:
        apply_revision(data, args.revision)
        name = data["version"]
        if not name.isalnum():
            raise ValueError(name)
    write(data, args.output or ROOT / "runs/quality" / name)
