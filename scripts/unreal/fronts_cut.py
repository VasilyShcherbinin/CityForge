"""Separate surveyed terrace fronts by exact source triangles, retaining all other faces."""

from functools import lru_cache

import export
import numpy as np
import trimesh
from exclude_union import array, face_keys, matching
from frontages import MODEL, REPORT
from marina_homes import V2
from photo_mirror import SAVED, read, rewrite


@lru_cache(maxsize=1)
def selection():
    if (
        export.digest(V2 / "model.glb") != MODEL
        or export.digest(V2 / "report.json") != REPORT
    ):
        raise ValueError("Use original v2 release")
    rows = read(V2 / "report.json")["buildings"]
    scene = trimesh.load_scene(V2 / "model.glb", process=False)
    frames = {}
    remove = []
    for row in rows:
        no, _, street = row["address"].partition(" ")
        if (
            row["model"] != "Terrace study"
            or street not in {"Andes Close", "Alcantara Crescent"}
            or no == "69"
        ):
            continue

        def get(role, row=row):
            i, j = row["faces"][role]
            points = scene.geometry[role].triangles[i:j, :, [0, 2, 1]].astype("f")
            points[:, :, 1] *= -1
            return points

        (door,) = [
            (a + b) * 0.5
            for a, b, c in get("Glass")[::2]
            if abs(np.linalg.norm(b - a) - 0.63) < 0.002
        ]
        for a, b, c in get("Masonry")[::2].astype(float):
            width = np.linalg.norm(b - a)
            if width < 5 or c[2] - a[2] < 8:
                continue
            t = (b - a) / width
            n = t[[1, 0, 2]] * [1, -1, 0]
            if abs((door - a) @ n - 0.08) > 0.002 or not 0 < (door - a) @ t < width:
                continue
            key = row["id"]
            if key in frames:
                raise ValueError(key)
            frames[key] = (a, b, n, width, c[2], int(no), street)
            for role, expected in [
                ("Masonry", 8),
                ("Glass", 12),
                ("Joinery", 276),
                ("Stonework", 218),
            ]:
                xyz = get(role)
                # Pediment returns run 310 mm behind the wall. Keep both
                # original masonry wall triangles as continuous backing.
                mask = ((xyz - a) @ n).min(axis=1) > -0.34
                if role == "Masonry":
                    mask &= xyz[:, :, 2].min(axis=1) > c[2] - 0.1
                if int(no) % 3:
                    expected = {
                        "Masonry": 0,
                        "Glass": 10,
                        "Joinery": 186,
                        "Stonework": 206,
                    }[role]
                if mask.sum() != expected:
                    raise ValueError((key, role, mask.sum()))
                remove.append(xyz[mask] * 100)
    if len(frames) != 47:
        raise ValueError(len(frames))
    return frames, np.concatenate(remove)


def build(out):
    frames, tris = selection()
    target = face_keys(tris)
    lo, hi = tris.min((0, 1)), tris.max((0, 1))
    index = read(SAVED / "SurveyVillage/index.json")
    counts = {}
    result = []
    for group in ["SurveyVillageBase", "SurveyVillage"]:
        folder = SAVED / group
        for row in read(folder / "manifest.json")["files"]:
            role = row["role"]
            if group == "SurveyVillageBase":
                if not row["actor"].startswith("CF_Marina_") or role not in {
                    "brick",
                    "paint",
                    "glass",
                    "stone",
                }:
                    continue
            elif not any(role in index[k]["faces"] for k in frames):
                continue
            path = folder / row["file"]
            if export.digest(path) != row["sha256"]:
                raise ValueError(path)
            raw = path.read_bytes()
            xyz = array(raw, "Vertices").reshape(-1, 3, 3)
            if group == "SurveyVillageBase":
                idx = matching(xyz, target, lo, hi)
                if not idx:
                    continue
                target.subtract(face_keys(xyz[idx]))
            else:
                idx = []
                for key, (a, b, n, *_) in frames.items():
                    start, end = index[key]["faces"][role]
                    dist = (xyz[start:end] / 100 - a) @ n
                    if np.any((dist < -0.45) & (dist > -8)):
                        raise ValueError((key, role))
                    hits = np.flatnonzero(dist.min(axis=1) > -0.45)
                    if not len(hits):
                        raise ValueError((key, role))
                    counts.setdefault(key, {})[role] = len(hits)
                    idx.extend(start + hits)
            result.append(rewrite(folder, row, raw, xyz, idx, out, retire=True))
    if any(target.values()) or counts.keys() != frames.keys():
        raise ValueError(target.total())
    print(
        "Cut",
        len(tris),
        "original and",
        sum(sum(v.values()) for v in counts.values()),
        "trim faces",
    )
    return result


if __name__ == "__main__":
    import bpy

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    dest = SAVED / "FrontsCheck"
    dest.mkdir(exist_ok=True)
    build(dest)
