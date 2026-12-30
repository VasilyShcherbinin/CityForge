"""Remeasure the revised street volumes on the pinned surface grid."""

import json
import sys
from pathlib import Path

import numpy as np
import quality
import roof_compare as rc
import shapely as sh
import trimesh
from shapely.affinity import translate

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unreal"))
from centre_views import OUT, read

SAVED = quality.SAVED / "Centre"


def scan():
    rows = read(OUT / "selection.json")
    report = rc.verified(rc.SOURCE)
    originals = {r["id"]: r for r in report["extension"]}
    scene = trimesh.load_scene(rc.SOURCE / "model.glb", process=False)
    edits = read(SAVED / "index.json")
    geometry = np.load(SAVED / "sites.npz")
    models = read(quality.STUDY / rc.MAP)["features"]
    sites = {
        f["id"]: translate(sh.geometry.shape(f["geometry"]), -442960, -110840)
        for f in models
        if f["id"] in edits
    }
    terrain = np.load(quality.STUDY / rc.DTM)["cm"]
    heights = np.load(quality.STUDY / rc.PROFILE)["heights"]
    survey = np.load(quality.SAVED / "Survey/sites.npz")
    stats = {}
    for j, row in enumerate(rows):
        k = row["id"]
        r = originals[k]
        site = sites[k]
        inner, margin = rc.inset(site)
        if row["fit"]["hits"] < 8:
            margin = 0.35
            inner = site.buffer(-margin)
        xy, absolute, obs = rc.samples(inner, heights, terrain)
        # Eight survey replacements supersede their original release meshes.
        if (k in survey) != (j in {17, 54, 55, 67, 174, 186, 206, 210}):
            raise ValueError("Unexpected Survey03 coverage " + k)
        pts = []
        if k in survey and not edits[k].get("survey"):
            pts.append(survey[k])
        elif not edits[k].get("replace"):
            for name, (start, end) in r["faces"].items():
                if name in (
                    "Foundations",
                    "District_Balconies",
                    "District_Balustrades",
                ) or (j in (26, 116) and name == "District_Roof_tiles"):
                    continue
                mesh = scene.geometry[name]
                pts.append(
                    mesh.vertices[mesh.faces[start:end]][:, :, [0, 2, 1]] * [1, -1, 1]
                )
        if k in geometry:
            pts.append(geometry[k])
        top = rc.roof_hits(np.concatenate(pts), xy)
        m = rc.metrics(top - r["ground"], obs)
        stats[k] = {
            "inset": margin,
            "absolute": rc.metrics(top, absolute),
            "terrain_span_m": round(float(np.ptp(absolute - obs)), 2),
            **m,
            "pass": bool(
                m["hits"] >= 8
                and m["coverage"] >= 0.9
                and m["median_abs_m"] <= 2
                and m["fraction_over_3m"] <= 0.25
            ),
        }
    (OUT / "roofs.json").write_text(json.dumps(stats, indent=1))
    print("Pass", sum(r.get("pass", False) for r in stats.values()), "of", len(stats))


if __name__ == "__main__":
    scan()
