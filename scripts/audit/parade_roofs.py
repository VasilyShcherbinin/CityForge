"""Check the 20 frontage footprints against the full inherited static roof layers."""

import json
import sys
from pathlib import Path

import numpy as np
import roof_compare as rc
from quality import digest, read

sys.path.insert(0, str(Path("scripts/three").resolve()))
import tower
from exclude_union import array

ROOT = Path("runs/parade")
BASE = ROOT / "SurveyStation06"
SRC = tower.SAVED / "Parade"


def scene_parts(level):
    originals = {
        p.stem: (p, item)
        for p, item, group in tower.inventory(tower.layout())
        if group is None
    }
    for folder in ("Station", "Parade"):
        src = tower.SAVED / folder
        for item in read(src / "manifest.json"):
            path = src / item["file"]
            originals[path.stem] = path, item
    scenes = [read(folder / "surfaces.json") for folder in [BASE, ROOT / level]]
    groups = [{m[0] for m in scene.values()} for scene in scenes]
    parts = [[], []]
    ground = np.fromfile(
        tower.SAVED.parent / "Content/CityForge/SurveyStation06/ground.bin",
        "u1",
        4120 * 6880,
    ).reshape(4120, 6880)
    with np.load(rc.STUDY / rc.DTM) as dtm:
        terrain = dtm["cm"]
    road = set()
    for name in sorted(groups[0] | groups[1]):
        path, item = originals[name]
        lo, hi = item["bounds_m"]
        if hi[0] < -1060 or lo[0] > -918 or hi[1] < 1040 or lo[1] > 1580:
            continue
        if digest(path) != item["sha256"]:
            raise ValueError(path)
        xyz = array(path.read_bytes(), "Vertices").reshape(-1, 3, 3) / 100
        if path.parent == SRC and "replaces" not in item:
            x, y, z = xyz.reshape(-1, 3).T
            i, j = ((1600 - y) * 2).astype(int), ((2240 + x) * 2).astype(int)
            height = z - terrain[i // 2, j // 2] / 100
            hit = (ground[i, j] >= 2) & (height < 2.0) & (height > -0.3)
            road.update(zip(i[hit].tolist(), j[hit].tolist()))
        # The lowest roof on this parade is over 20 m ODN. Discard terrain,
        # vehicles and low street props rather than crediting them as roof hits.
        keep = (
            (xyz[:, :, 0].max(1) >= -1060)
            & (xyz[:, :, 0].min(1) <= -918)
            & (xyz[:, :, 1].max(1) >= 1040)
            & (xyz[:, :, 1].min(1) <= 1580)
            & (xyz[:, :, 2].max(1) > 20)
        )
        if keep.any():
            local = xyz[keep]
            for n, group in enumerate(groups):
                if name in group:
                    parts[n].append(local)
    print(
        "Road or parking cells with low vertices",
        len(road),
        sorted(road)[:10],
        flush=True,
    )
    return [np.concatenate(part) for part in parts], sorted(road)


def check(level):
    report = rc.verified(rc.SOURCE)
    source = {r["id"]: r for r in report["buildings"] + report["extension"]}
    parts, road = scene_parts(level)
    with np.load(rc.STUDY / rc.DTM) as dtm, np.load(rc.STUDY / rc.PROFILE) as profile:
        terrain, heights = dtm["cm"], profile["heights"]
    results = {}
    for row in read(Path("studies/city-centre/three/review.json")):
        key = row["id"]
        site = rc.footprint(key, report["origin_bng"])
        area, margin = rc.inset(site)
        xy, obs, rel = rc.samples(area, heights, terrain)
        item = {"margin": margin}
        for stage, triangles in zip(("parent", "revised"), parts, strict=True):
            x0, y0, x1, y1 = area.bounds
            a, b = triangles[:, :, :2].min(1).T
            c, d = triangles[:, :, :2].max(1).T
            tri = triangles[(a <= x1) & (b <= y1) & (c >= x0) & (d >= y0)]
            pred = rc.roof_hits(tri, xy)
            item[stage] = rc.metrics(pred, obs)
            item[stage + "_ndsm"] = rc.metrics(pred - source[key]["ground"], rel)
        results[key] = item
        print(
            row["key"],
            [
                (m["hits"], m["cells"], m["median_abs_m"], m["over_3m"])
                for m in [item["parent"], item["revised"]]
            ],
            flush=True,
        )
    (ROOT / level / "roof.json").write_text(
        json.dumps(
            {
                "buildings": results,
                "low_road_cells": road,
                "manifest": digest(SRC / "manifest.json"),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    check(sys.argv[1])
