"""Mirror only the 12 Andes Close street elevation, anchored on the stock wall.
Stock face identity and SurveyVillage address ranges are checked independently.
"""

import json
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch

import bpy
import export
import numpy as np
import trimesh
from exclude_union import array, attributes, face_keys, matching
from finish_windows import openings
from frontages import MODEL, REPORT
from photo_andes import V2, frame

ID = "way/184996724"
SAVED = Path("unreal/CityForge/Saved")


def read(path):
    return json.loads(path.read_bytes())


@lru_cache(maxsize=1)
def source():
    if (
        export.digest(V2 / "model.glb") != MODEL
        or export.digest(V2 / "report.json") != REPORT
    ):
        raise ValueError("Requires original v2")
    scene = trimesh.load_scene(V2 / "model.glb", process=False)
    row = next(b for b in read(V2 / "report.json")["buildings"] if b["id"] == ID)
    a, b, _, _, basis = frame(scene, row)
    selected = []
    # The last 84 Joinery faces have already moved to 11 with the gable.
    for role, i, j in [
        ("Joinery", 144, 336),
        ("Stonework", 96, 314),
        ("Glass", 16, 28),
    ]:
        start, end = row["faces"][role]
        xyz = scene.geometry[role].triangles[start:end, :, [0, 2, 1]].astype("f")
        xyz[:, :, 1] *= -1
        if not np.all((xyz[i:j] - a) @ basis[1] > -0.01) or not np.all(
            (xyz[:i] - a) @ basis[1] < -10
        ):
            raise ValueError(role)
        selected.append(xyz[i:j] * 100)
    return (a + b) * 0.5, basis, np.concatenate(selected)


def front(points):
    center, basis, _ = source()
    p = (points - center) @ basis.T
    if np.any(abs(p[:, :, 0]) > 2.64) or np.any(
        (p[:, :, 1] < -0.1) & (p[:, :, 1] > -10)
    ):
        raise ValueError("Unexpected address bounds")
    return np.flatnonzero(p[:, :, 1].min(1) > -0.1)


def reflect(xyz):
    center, basis, _ = source()
    t = basis[0]
    return (xyz - 2 * ((xyz - center) @ t)[:, :, None] * t)[:, [0, 2, 1]]


def overlay(ident, m):
    if ident == ID:
        for faces in m.parts.values():
            p = np.array([v for v, c in faces])
            idx = front(p)
            for i, q in zip(idx, reflect(p[idx]), strict=True):
                faces[i] = (q, faces[i][1])
    return m


def flat_normals():
    # The Blender exporter can emit one zero split normal on a thin
    # triangle. Copy the valid flat face direction to that corner only.
    from io_scene_fbx import encode_bin

    store = encode_bin.FBXElem.add_float64_array

    def write_array(element, values):
        if element.id == b"Normals":
            shape = np.shape(values)
            values = np.asarray(values).copy().reshape(-1, 3, 3)
            missing = np.linalg.norm(values, axis=2) < 0.0001
            ids, corners = np.nonzero(missing)
            direction = values[ids].sum(axis=1)
            norms = np.linalg.norm(direction, axis=1)
            if np.any(norms < 0.9):
                raise ValueError("No valid flat normal")
            values[ids, corners] = direction / norms[:, None]
            values = values.reshape(shape)
        return store(element, values)

    return patch.object(encode_bin.FBXElem, "add_float64_array", write_array)


def rewrite(folder, row, raw, xyz, idx, out, *, retire=False, windows=None):
    actor = row.get("actor", Path(row["file"]).stem)
    parent = row["replaces"] if folder == out else Path(row["file"]).stem
    uv, rgba = attributes(raw)
    extra = {}
    if row["role"] == "glass":
        finish = next(
            f
            for f in read(windows or SAVED / "Finish/manifest.json")["files"]
            if f["actor"] == actor
        )
        if finish["parent_sha256"] != row["sha256"]:
            raise ValueError(actor)
        parent = Path(finish["file"]).stem
        extra, _, count = openings(xyz / 100)
        if count != finish["panels"]:
            raise ValueError("Lost window UVs")
    untouched = np.ones(len(xyz), dtype=bool)
    untouched[idx] = False
    orig = array(raw, "Normals").reshape(-1, 3, 3)
    if retire:
        if len(idx) != len(xyz) - untouched.sum():
            raise ValueError("Duplicate face selection")
        points, uv, rgba, orig = (x[untouched] for x in (xyz, uv, rgba, orig))
        extra = {k: v[untouched] for k, v in extra.items()}
        untouched = np.ones(len(points), dtype=bool)
        path = out / f"SM_CF_Retained_{actor}.fbx"
    else:
        points = xyz.copy()
        points[idx] = (reflect(points[idx] / 100) * 100).astype("f")
        # Preserve corner attributes, including all three Finish layers.
        for attr in (uv, rgba, *extra.values()):
            attr[idx] = attr[idx][:, [0, 2, 1]]
        path = out / f"SM_CF_Hand_{actor}.fbx"
    with flat_normals():
        result = export.export_piece(
            path,
            points / 100,
            rgba.astype("f"),
            row["role"],
            surface_uv=uv,
            extra_uvs=extra,
        )
    check = path.read_bytes()
    xyz2 = array(check, "Vertices").reshape(-1, 3, 3)
    for before, after in zip(
        (points, uv, rgba), (xyz2, *attributes(check)), strict=True
    ):
        if not np.array_equal(before, after):
            raise ValueError(f"{actor} attribute mismatch")
    new = array(check, "Normals").reshape(-1, 3, 3)
    keep = (np.linalg.norm(orig, axis=2) > 0.0001) & untouched[:, None]
    if not np.allclose(np.linalg.norm(new, axis=2), 1, atol=0.0001):
        raise ValueError("Non-unit normal in " + actor)
    if not np.array_equal(orig[keep], new[keep]):
        raise ValueError(f"{actor} changed unrelated normals")
    if extra:
        # Decode the three FBX layers independently after the interleaved UV0.
        cursor = 0
        for expected in (uv, *extra.values()):
            layer = check.index(b"\x02UVd", cursor)
            cursor = check.index(b"\x07UVIndexi", layer) + 9
            values = array(check[layer:], "UV").reshape(-1, 2)
            indices = array(check[layer:], "UVIndex", indices=True)
            actual = values[indices].reshape(-1, 3, 2)
            if not np.array_equal(actual, expected):
                raise ValueError(f"{actor} extra UV layer changed")
    print(actor, parent, len(idx), flush=True)
    return result | {
        "actor": actor,
        "replaces": parent,
        "removed": len(idx)
        if retire
        else row.get("removed", 0)
        if folder == out
        else 0,
        "mirrored": 0 if retire else len(idx),
        "source_sha256": (
            finish["sha256"]
            if extra
            else row["source_sha256"]
            if folder == out
            else row["sha256"]
        ),
    }


def build(replacements, out):
    result = {r["actor"]: r for r in replacements}
    triangles = source()[2]
    target = face_keys(triangles)
    lo, hi = triangles.min((0, 1)), triangles.max((0, 1))
    spans = read(SAVED / "SurveyVillage/index.json")[ID]["faces"]
    for group in ["SurveyVillageBase", "SurveyVillage"]:
        for row in read(SAVED / group / "manifest.json")["files"]:
            folder = SAVED / group
            if group == "SurveyVillageBase":
                if not row["actor"].startswith("CF_Marina_") or row["role"] not in {
                    "paint",
                    "stone",
                    "glass",
                }:
                    continue
                if row["actor"] in result:
                    row = result[row["actor"]]
                    folder = out
            elif row["role"] not in spans:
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
                start, end = spans[row["role"]]
                idx = front(xyz[start:end] / 100) + start
                if (
                    len(idx)
                    != {"paint": 394, "plain": 296, "glass": 2, "stone": 48}[
                        row["role"]
                    ]
                ):
                    raise ValueError("Wrong address spans")
            edited = rewrite(folder, row, raw, xyz, idx, out)
            result[edited["actor"]] = edited
    if any(target.values()):
        raise ValueError(f"Missing {target.total()} faces")
    return list(result.values())


if __name__ == "__main__":
    from exclude_empress import subtract_group
    from photo_andes import removals

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    out = SAVED / "PhotoMirror"
    out.mkdir(exist_ok=True)
    base = SAVED / "SurveyVillageBase"
    targets = removals()
    sources = [
        (base, r)
        for r in read(base / "manifest.json")["files"]
        if r["actor"].startswith("CF_Marina_") and r["role"] != "glass"
    ]
    items = build(subtract_group(sources, targets, targets[:0], out, "PhotoBase"), out)
    (out / "replaced.json").write_text(json.dumps(items, indent=2))
