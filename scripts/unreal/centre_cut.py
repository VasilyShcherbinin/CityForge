"""Retire the solid bridge, canopy and shelter. Remove superseded balcony panels."""

import json
import math
from collections import Counter
from pathlib import Path

import export
import numpy as np
from exclude_union import DATA, array, face_keys, matching
from photo_mirror import SAVED, read, rewrite

OVERHEAD = {82, 143, 154, 168}
FLAT = {14, 16, 26, 73, 89, 91, 116, 161}


def cut(scene, rows, originals, out):
    desired = []
    for j, row in enumerate(rows):
        for role, (i, k) in originals[row["id"]]["faces"].items():
            if (
                j not in OVERHEAD
                and role not in ("District_Balconies", "District_Balustrades")
                and not (j in FLAT and role == "District_Roof_tiles")
            ):
                continue
            xyz = scene.geometry[role].triangles[i:k, :, [0, 2, 1]].astype("f")
            xyz[:, :, 1] *= -1
            desired.append(xyz * 100)
    # A generated double-run fence closes the Mamas & Papas entrance.
    boundary = np.load(SAVED / "Urban/boundary.npz")["tri"]
    mask = np.load(Path("runs/centre/entrance.npy"))
    desired.append(boundary[mask].astype("f") * 100)
    target = np.concatenate(desired)
    lo, hi = target.min((0, 1)), target.max((0, 1))
    expected = face_keys(target)
    active = read(Path("runs/centre/SurveyAreas03/surfaces.json"))
    sources = {}
    for f in [
        DATA,
        SAVED / "Urban",
        *[SAVED / s for s in ("UnionBase", "EmpressBase", "QuayBase", "SurveyBase")],
    ]:
        for item in read(f / "manifest.json")["files"]:
            sources[Path(item["file"]).stem] = (f, item)
    windows = SAVED / "Areas/Windows/manifest.json"
    parents = {f["actor"]: f["replaces"] for f in read(windows)["files"]}
    removed = Counter()
    changes = []
    for actor, (name, _, _) in active.items():
        if not actor.startswith("SM_CF_Boundary_") and (
            not actor.startswith("CF_Outer_")
            or actor.split("_")[2]
            not in {
                "brick",
                "glass",
                "ashlar",
                "stone",
                "plain",
                "paint",
                "tile",
            }
        ):
            continue
        folder, item = sources[parents.get(actor, name)]
        path = folder / item["file"]
        if export.digest(path) != item["sha256"]:
            raise ValueError(actor)
        raw = path.read_bytes()
        xyz = array(raw, "Vertices").reshape(-1, 3, 3)
        ids = matching(xyz, expected, lo, hi)
        if ids:
            removed.update(face_keys(xyz[ids]))
            change = rewrite(
                folder, item, raw, xyz, ids, out, retire=True, windows=windows
            )
            if change["actor"] != actor or change["replaces"] != name:
                raise ValueError(actor)
            changes.append(change)
    if expected != removed:
        raise ValueError((expected.total(), removed.total()))
    (out / "replaced.json").write_text(json.dumps(changes, indent=1))


def overhead(m, r, j):
    z = r["ground"]
    if j == 143:
        m.angles.append((0.159, -1143.6, 1068))
        m.box(0, 0, z + 4.12, 16, 12.4, 0.54, (39, 93, 155), "paint")
        m.box(-4, 0, z - 0.2, 3.8, 5.2, 4.34, (69, 98, 114), "glass")
        for x in (-7.25, 0, 7.25):
            for y in (-4.6, 4.6):
                m.box(x, y, z - 0.22, 0.24, 0.24, 4.5, (49, 57, 63), "paint")
        m.angles.pop()
        return
    if j == 82:
        m.angles.append((math.atan2(20.3, 29.4), -1251.75, 837.91))
        m.box(0, 0, z + 6.45, 36.6, 6.16, 4.7, (164, 159, 148), "plain")
        m.box(0, 0, z + 6.28, 36.9, 6.22, 0.35, (60, 63, 61), "paint")
        m.box(0, 0, z + 11.15, 36.8, 6.4, 0.26, (100, 105, 108), "plain")
        for s in (-1, 1):
            m.box(s * 16.65, 0, z - 0.48, 2.9, 5.9, 7.2, (163, 80, 55), "brick")
            m.box(0, s * 3.11, z + 7.56, 35.4, 0.08, 1.92, (59, 83, 99), "glass")
            for x in np.linspace(-17.6, 17.6, 25):
                m.box(x, s * 3.17, z + 7.52, 0.072, 0.08, 2.04, (71, 74, 77), "paint")
        m.angles.pop()
        return
    for x, y, angle, width, depth, height in (
        [(-1141.58, 1146.94, 1.804, 8.85, 1.8, 2.55)]
        if j == 168
        else [
            (-1005.31, 1092.1, 0.101, 17.6, 1.62, 3.42),
            (-996.94, 1101.9, 1.656, 17, 1.39, 3.42),
        ]
    ):
        m.angles.append((angle, x, y))
        m.box(0, 0, z + height - 0.25, width, depth, 0.24, (121, 126, 123), "plain")
        for u in np.linspace(0.32 - width / 2, width / 2 - 0.32, round(width / 3) + 1):
            m.box(u, 0.16, z - 0.8, 0.095, 0.1, height + 0.8, (61, 70, 71), "paint")
        if j == 168:
            m.box(0, 0.09, z + 0.46, 6.7, 0.34, 0.13, (86, 99, 110), "paint")
            m.box(-4, 0, z + 0.31, 0.09, 1.61, 1.81, (91, 110, 119), "glass")
        m.angles.pop()
