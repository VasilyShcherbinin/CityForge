"""Screen the original Quay03 D set against the pinned survey. No network or UE required."""

import argparse
import json
from pathlib import Path

import numpy as np
import quality
import roof_compare as rc
import shapely as sh
import trimesh
from shapely.affinity import translate

OUT = Path("runs/suspects")
BASE = Path("runs/quality/Quay03/audit.json")
EXTRA = {f"way/{n}" for n in range(1354212915, 1354212920)}
SAVED = quality.SAVED / "Survey"
STUDY = quality.STUDY


def scan(revised=False):
    OUT.mkdir(parents=True, exist_ok=True)
    report = rc.verified(rc.SOURCE)
    parent = quality.read(BASE)
    ids = {b["id"] for b in parent["buildings"] if b["grade"] == "D"}
    if (
        parent["version"] != "Quay03"
        or len(ids) != 64
        or parent["model"] != report["glb_sha256"]
    ):
        raise ValueError("Expected the Quay03 screening cohort")
    keys = ids | EXTRA
    rows = {
        b["id"]: b for b in report["buildings"] + report["extension"] if b["id"] in keys
    }
    scene = trimesh.load_scene(rc.SOURCE / "model.glb", process=False)
    sites = {
        f["id"]: translate(
            sh.geometry.shape(f["geometry"]),
            -report["origin_bng"][0],
            -report["origin_bng"][1],
        )
        for f in quality.read(STUDY / rc.MAP)["features"]
        if f["id"] in keys
    }
    if rows.keys() != keys or sites.keys() != keys:
        raise ValueError("Expected exact source footprints")
    terrain = np.load(STUDY / rc.DTM)["cm"]
    heights = np.load(STUDY / rc.PROFILE)["heights"]
    new = dict(np.load(SAVED / "sites.npz", allow_pickle=False)) if revised else {}
    if new.keys() - keys:
        raise ValueError("Model outside selection")
    records = {}
    for k in sorted(keys):
        site = sites[k]
        row = rows[k]
        old = rc.indexed(scene, row)
        inner, margin = rc.inset(site)
        data = rc.samples(inner, heights, terrain)
        full = rc.samples(site, heights, terrain)
        _xy, _z, h = data
        metrics = rc.compare(data, old, new.get(k), row["ground"])
        if (
            metrics["baseline_ndsm"]["hits"] != row["fit"]["hits"]
            or abs(metrics["baseline_ndsm"]["median_abs_m"] - row["fit"]["median"])
            > 0.011
        ):
            raise ValueError((k, metrics, row["fit"]))
        records[k] = {
            "suspect": k in ids,
            "ground": row["ground"],
            "margin": margin,
            "inset": metrics,
            "full": rc.compare(full, old, new.get(k), row["ground"]),
            "percentiles": np.round(np.percentile(h, [10, 25, 50, 75, 90]), 2).tolist(),
            "low": int((h < 1).sum()),
            "bounds": site.bounds,
        }
        if not revised:
            records[k].update(
                geometry=sh.to_wkt(site, rounding_precision=5),
                points=np.column_stack(full).round(3).tolist(),
            )
    out = OUT / ("checks.json" if revised else "sites.json")
    out.write_text(json.dumps(records, allow_nan=False))
    print(
        "Screened",
        len(ids),
        "suspects and",
        len(EXTRA),
        "neighbours.",
        len(new),
        "replacement meshes.",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--revised", action="store_true")
    scan(p.parse_args().revised)
