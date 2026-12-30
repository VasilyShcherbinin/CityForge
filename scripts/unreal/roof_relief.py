"""Low-resolution raised roof volumes from Southampton's archived one metre returns."""

import json
import sys
from pathlib import Path

import numpy as np
import shapely as sh
from scipy import ndimage

ROOT = Path("studies/ocean-village")
MODELS = {
    "Apartment or campus block",
    "Street block",
    "Utility envelope",
    "Workshop / vehicle bays",
    "Shopfront",
}


def clusters(plate, top, surface):
    """Retain compact, flat-topped islands only on an independently confirmed datum."""
    core = plate.buffer(-1.4)
    if core.is_empty:
        return
    l, b, r, t = core.bounds
    y, x = np.mgrid[
        max(0, int(1600 - t)) : min(2060, int(1600 - b) + 1),
        max(0, int(l + 2240)) : min(3440, int(r + 2240) + 1),
    ]
    east, north = x - 2239.5, 1599.5 - y
    valid = sh.contains_xy(core, east, north)
    delta = surface[y, x] - top
    if np.count_nonzero(valid) < 50 or np.mean(abs(delta[valid]) < 0.65) < 0.50:
        return
    labels, _n = ndimage.label(valid & (delta > 0.82) & (delta < 4.6))
    taken = []
    for i, s in enumerate(ndimage.find_objects(labels), 1):
        use = labels[s] == i
        if not 6 <= use.sum() <= min(180, plate.area * 0.22):
            continue
        z = delta[s][use]
        if np.percentile(z, 85) - np.percentile(z, 15) > 0.62:
            continue
        points = sh.multipoints(np.column_stack([east[s][use], north[s][use]]))
        box = sh.minimum_rotated_rectangle(sh.MultiPoint(points))
        if box.area < 1.5:
            continue
        rect = box.buffer(0.28, join_style="mitre")
        if (
            rect.area > use.sum() * 1.45
            or not plate.contains(rect)
            or any(rect.intersects(g) for g in taken)
        ):
            continue
        taken.append(rect)
        yield (
            np.asarray(sh.orient_polygons(rect).exterior.coords)[:4],
            float(np.median(z)),
            int(use.sum()),
        )


def generate(source, out):
    import trimesh
    from export import digest
    from frontages import MODEL, REPORT

    assert (
        digest(source / "model.glb") == MODEL
        and digest(source / "report.json") == REPORT
    )
    scene = trimesh.load_scene(source / "model.glb", process=False)
    report = json.loads((source / "report.json").read_text(encoding="utf8"))
    heights = np.load(ROOT / "osm/profiles.npz")["heights"].astype(float)
    surface = (np.load(ROOT / "elevation/terrain.npz")["cm"] + heights) * 0.01
    surface[heights == -32768] = np.nan
    triangles = []
    colors = []
    evidence = {}

    def quad(corners, col):
        triangles.extend(np.array(corners)[[[0, 1, 2], [0, 2, 3]]])
        colors.extend([col, col])

    def slab(xy, low, high, side, cap):
        a, b = [np.column_stack([xy, np.full(4, z)]) for z in (low, high)]
        quad(b, cap)
        for i in range(4):
            j = (i + 1) % 4
            quad([a[i], a[j], b[j], b[i]], side)

    for row in report["buildings"] + report["extension"]:
        if row["model"] not in MODELS or row.get("evidence") == "Individual study":
            continue
        for key in ("District_Roofs", "District_Roof_tiles"):
            if key not in row["faces"]:
                continue
            i, j = row["faces"][key]
            xyz = scene.geometry[key].triangles[i:j]
            if len(xyz) == 0 or np.ptp(xyz[:, :, 1]) > 0.025:
                continue
            top = float(xyz[0, 0, 1])
            plate = sh.union_all(sh.polygons(xyz[:, :, [0, 2]] * [1, -1]))
            if plate.area < 160:
                continue
            for xy, h, n in clusters(plate, top, surface):
                evidence.setdefault(row["id"], []).append(
                    {"xy": xy.round(3).tolist(), "base": top, "rise": h, "cells": n}
                )
                slab(xy, top - 0.035, top + h - 0.11, [119, 122, 120], [125, 124, 116])
                slab(xy, top + h - 0.11, top + h - 0.07, [65, 68, 70], [89, 90, 87])
                slab(xy, top + h - 0.07, top + h, [150, 151, 145], [171, 170, 159])
    print(len(evidence), "buildings", len(triangles) // 30, "raised volumes")
    if not evidence:
        raise ValueError("No supported relief")
    (out / "relief.json").write_text(json.dumps(evidence, indent=2))
    np.savez(
        out / "relief.npz",
        tri=np.asarray(triangles, dtype="f"),
        colors=np.asarray(colors),
    )


if __name__ == "__main__":
    generate(Path(sys.argv[1]), Path("unreal/CityForge/Saved/Urban"))
