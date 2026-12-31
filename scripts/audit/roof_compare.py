"""Compare v2 and rebuilt triangles against the same Southampton roof cells.

Use way/NUMBER or relation/NUMBER, an NPZ with triangles[N,3,3] in local
east/north/metres ODN (or '-' for baseline only), and the output JSON path.
"""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import shapely as sh
import trimesh
from shapely.affinity import translate

from cityforge.ocean import terminus
from cityforge.ocean.terrain import NORTH, WEST

if __package__:
    from .quality import REPORT, ROOT, STUDY, digest, read
else:
    from quality import REPORT, ROOT, STUDY, digest, read

SOURCE = ROOT / "runs/v2/glb/CityForge"
MAP = "osm/itchen.geojson"
DTM = "elevation/terrain.npz"
PROFILE = "osm/profiles.npz"


def verified(source):
    report = source / "report.json"
    if digest(report) != REPORT:
        raise ValueError("Expected the pinned Southampton v2 report")
    data = read(report)
    if digest(source / "model.glb") != data["glb_sha256"]:
        raise ValueError("Model hash does not match the verified report")
    for name in (MAP, DTM, PROFILE):
        # Git may check out GeoJSON with CRLF. Use the archived LF bytes for
        # that text file alone, leaving the release and binary hashes strict.
        path = STUDY / name
        sha = (
            hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
            if name == MAP
            else digest(path)
        )
        if sha != data["inputs"][name]:
            raise ValueError(f"Source hash mismatch for {name}")
    return data


def footprints(keys, origin):
    """Read and partition the survey once per batch, including both Terminus sites."""
    # Use the original millimetre map and holes. The release outline contains
    # only exterior rings, rounded to centimetres.
    wanted = set(keys) | {terminus.HOTEL, terminus.CAFE}
    sites = {}
    for f in read(STUDY / MAP)["features"]:
        if f["id"] in wanted:
            sites[f["id"]] = (
                translate(sh.geometry.shape(f["geometry"]), -origin[0], -origin[1]),
                f["properties"],
            )
    terminus.partition(sites)
    return {key: geom for key, (geom, _) in sites.items()}


def footprint(key, origin):
    return footprints([key], origin)[key]


def inset(site):
    # Same fallback as cityforge.ocean.profiles.samples for narrow buildings.
    for margin in (1.5, 0.35):
        area = site.buffer(-margin)
        if not area.is_empty and (margin == 0.35 or area.area >= 8):
            return area, margin
    return site, 0.0


def samples(area, heights, terrain):
    """Return only valid 1 m cell centres, absolute DSM and relative nDSM."""
    if heights.shape != terrain.shape:
        raise ValueError("Grid shapes differ")
    x0, y0, x1, y1 = area.bounds
    i, j = np.mgrid[
        max(0, int(NORTH - y1)) : min(len(heights), int(NORTH - y0) + 1),
        max(0, int(x0 - WEST)) : min(heights.shape[1], int(x1 - WEST) + 1),
    ]
    x, y = WEST + j + 0.5, NORTH - i - 0.5
    mask = sh.contains_xy(area, x, y) & (heights[i, j] != -32768)
    xy = np.column_stack((x[mask], y[mask]))
    relative = heights[i[mask], j[mask]].astype(float) / 100
    return xy, relative + terrain[i[mask], j[mask]] / 100, relative


def baseline(model, row):
    return indexed(trimesh.load_scene(model, process=False), row)


def indexed(scene, row):
    parts = []
    for name, (start, end) in row["faces"].items():
        if name == "Foundations":
            continue
        mesh = scene.geometry[name]
        if not 0 <= start <= end <= len(mesh.faces):
            raise ValueError(f"Invalid face interval in {name}")
        parts.append(mesh.vertices[mesh.faces[start:end]])
    return np.concatenate(parts)[:, :, [0, 2, 1]] * [1, -1, 1]


def roof_hits(triangles, xy):
    """Vertical rays. Keep the highest hit, including any overlapping roof layers."""
    if triangles.ndim != 3 or triangles.shape[1:] != (3, 3) or not len(triangles):
        raise ValueError("Expected a nonempty array of shape (N, 3, 3)")
    if triangles.dtype.kind not in "fiu" or not np.isfinite(triangles).all():
        raise ValueError("Invalid triangle coordinates")
    a, b, c = triangles.astype(float, copy=False).transpose(1, 0, 2)
    u, v = b - a, c - a
    det = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
    top = np.full(len(xy), -np.inf)
    order = np.argsort(xy[:, 0])
    x = xy[order, 0]
    l, bottom = triangles[:, :, :2].min(1).T
    r, north = triangles[:, :, :2].max(1).T
    left = np.searchsorted(x, l)
    right = np.searchsorted(x, r, side="right")
    for i in np.flatnonzero((abs(det) > 1e-5) & (left < right)):
        ids = order[left[i] : right[i]]
        y = xy[ids, 1]
        ids = ids[(bottom[i] <= y) & (y <= north[i])]
        if not len(ids):
            continue
        dx, dy = (xy[ids] - a[i, :2]).T
        s = (dx * v[i, 1] - dy * v[i, 0]) / det[i]
        t = (dy * u[i, 0] - dx * u[i, 1]) / det[i]
        hit = (s >= -1e-7) & (t >= -1e-7) & (s + t <= 1.0000001)
        z = a[i, 2] + s[hit] * u[i, 2] + t[hit] * v[i, 2]
        top[ids[hit]] = np.maximum(top[ids[hit]], z)
    return top


def metrics(prediction, observed):
    signed = prediction - observed
    signed = signed[np.isfinite(signed)]
    err = abs(signed)
    n = len(err)
    quantiles = [10, 25, 50, 75, 90, 95, 99]
    return {
        "cells": len(observed),
        "hits": n,
        "coverage": round(n / len(observed), 6) if len(observed) else None,
        "over_3m": int((err > 3).sum()),
        "fraction_over_3m": round(float((err > 3).mean()), 6) if n else None,
        "median_abs_m": round(float(np.median(err)), 4) if n else None,
        "mean_abs_m": round(float(err.mean()), 4) if n else None,
        "mean_signed_m": round(float(signed.mean()), 4) if n else None,
        "abs_quantiles_m": {
            f"p{p}": round(float(v), 4)
            for p, v in zip(quantiles, np.percentile(err, quantiles), strict=True)
        }
        if n
        else None,
    }


def compare(data, original, revised, ground):
    xy, observed, relative = data
    old = roof_hits(original, xy)
    result = {
        "baseline": metrics(old, observed),
        "baseline_ndsm": metrics(old - ground, relative),
    }
    if revised is not None:
        new = roof_hits(revised, xy)
        both = np.isfinite(old) & np.isfinite(new)
        result["revised"] = metrics(new, observed)
        result["paired"] = {
            "baseline": metrics(old[both], observed[both]),
            "revised": metrics(new[both], observed[both]),
        }
    return result


def evaluate(key, npz=None, source=SOURCE):
    report = verified(source)
    rows = report["buildings"] + report["extension"]
    (row,) = [r for r in rows if r["id"] == key]
    site = footprint(key, report["origin_bng"])
    original = baseline(source / "model.glb", row)
    revised = None
    if npz is not None:
        with np.load(npz, allow_pickle=False) as f:
            revised = f["triangles"]
    with np.load(STUDY / DTM) as f, np.load(STUDY / PROFILE) as g:
        terrain, heights = f["cm"], g["heights"]
    result = {
        "id": key,
        "name": row.get("name"),
        "glb_sha256": report["glb_sha256"],
        "report_sha256": REPORT,
        "inputs": {k: report["inputs"][k] for k in (DTM, PROFILE, MAP)},
        "revised_sha256": digest(npz) if npz is not None else None,
        "origin_bng": report["origin_bng"],
        "ground_odn_m": row["ground"],
        "v2_report_fit": row["fit"],
        "datum": "Metres ODN. Positive signed error means the model sits above the survey.",
        "note": "Baseline and revised compare to DTM + nDSM. Baseline_ndsm subtracts the model site datum for the archived flat-stage comparison. Paired metrics use common hits only. This measures fit to modelling data.",
    }
    inner, margin = inset(site)
    for name, area, shrink in (("inset", inner, margin), ("full", site, 0.0)):
        result[name] = {"margin_m": shrink} | compare(
            samples(area, heights, terrain), original, revised, row["ground"]
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id")
    parser.add_argument("revision")
    parser.add_argument("output", type=Path)
    parser.add_argument("--source", type=Path, default=SOURCE)
    args = parser.parse_args()
    npz = None if args.revision == "-" else Path(args.revision)
    result = evaluate(args.id, npz, args.source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )
    for area in ("inset", "full"):
        for key in ("baseline", "baseline_ndsm", "revised"):
            if key in result[area]:
                row = result[area][key]
                print(
                    area,
                    key,
                    row["hits"],
                    "/",
                    row["cells"],
                    "median",
                    row["median_abs_m"],
                    "over 3 m",
                    row["over_3m"],
                )


if __name__ == "__main__":
    main()
