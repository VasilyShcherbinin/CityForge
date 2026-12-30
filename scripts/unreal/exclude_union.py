"""Subtract only the generic 100 Canute Road envelope from the Southampton v2 FBXs.

Run in the Blender Python environment with the extracted GLB release directory.
The byte-level matcher is specific to v2's unindexed, linear-colour FBX export.
Keep the foundations. No edits are made to the original meshes or model.
"""

import json
import struct
import sys
import zlib
from collections import Counter
from pathlib import Path
from unittest.mock import patch

import numpy as np

PROJECT = Path("unreal/CityForge")
DATA = PROJECT / "Data"
OUT = (PROJECT / "Saved/UnionBase").resolve()


def array(data, name, *, indices=False):
    tag = bytes([len(name)]) + name.encode() + (b"i" if indices else b"d")
    pos = data.index(tag) + len(tag)
    n, encoding, size = struct.unpack_from("<III", data, pos)
    buf = data[pos + 12 : pos + 12 + size]
    if encoding:
        buf = zlib.decompress(buf)
    return np.frombuffer(buf, "<i4" if indices else "<f8", n)


def attributes(data):
    """Read face-corner data in source order. Reject shared or reordered vertices."""
    indices = array(data, "PolygonVertexIndex", indices=True)
    expected = np.arange(len(indices), dtype=np.int32)
    expected[2::3] = ~expected[2::3]
    if not np.array_equal(indices, expected):
        raise ValueError("Expected a v2 triangle soup")
    uv = array(data, "UV").reshape(-1, 2)[array(data, "UVIndex", indices=True)]
    rgba = array(data, "Colors").reshape(-1, 4)[array(data, "ColorIndex", indices=True)]
    return uv.reshape(-1, 3, 2), rgba.reshape(-1, 3, 4)


def face_keys(triangles):
    """FBX stores the ENU coordinates after float32 conversion to centimetres."""
    return Counter(t.tobytes() for t in triangles.astype("<f4", copy=False))


def matching(xyz, target, lo, hi):
    # A box only accelerates lookup. Removal requires all nine values and winding.
    candidates = np.flatnonzero(np.all((xyz[:, 0] >= lo) & (xyz[:, 0] <= hi), axis=1))
    return [int(i) for i in candidates if xyz[i].astype("<f4").tobytes() in target]


def subtract(item, xyz, data, matched, *, destination=None):
    import export

    keep = np.ones(len(xyz), dtype=bool)
    keep[matched] = False
    original = Path(item["file"]).stem
    path = destination or OUT / f"SM_CF_Clean_{original}.fbx"
    points, uv, rgba = [a[keep] for a in (xyz, *attributes(data))]
    # Reprojection after centimetre quantisation can move UV seams. Supply the
    # original corner UVs to this one export without changing the base exporter.
    with patch.object(export, "texture_coordinates", return_value=uv.astype("f")):
        result = export.export_piece(path, points / 100, rgba.astype("f"), item["role"])
    written = path.read_bytes()
    check = (array(written, "Vertices").reshape(-1, 3, 3), *attributes(written))
    for label, src, dst in zip(
        ("vertices", "UV", "colour"), (points, uv, rgba), check, strict=True
    ):
        if not np.array_equal(src, dst):
            raise ValueError(f"{path.name} changed retained {label} data")
    if not np.array_equal(
        array(data, "Normals").reshape(-1, 3, 3)[keep],
        array(written, "Normals").reshape(-1, 3, 3),
    ):
        raise ValueError(f"{path.name} changed retained normals")
    if result["triangles"] + len(matched) != item["triangles"]:
        raise ValueError(f"{path.name} triangle count mismatch")
    return result | {"replaces": original, "removed": len(matched)}


def main(source):
    import bpy
    import trimesh
    from export import digest
    from frontages import MODEL, REPORT, UNION

    model = source / "model.glb"
    report = source / "report.json"
    manifest = json.loads((DATA / "manifest.json").read_text())
    if digest(model) != MODEL or digest(report) != REPORT or manifest["model"] != MODEL:
        raise ValueError("Use matching Southampton v2 UE and GLB releases")
    records = json.loads(report.read_text(encoding="utf8"))
    (row,) = [
        r for r in records["buildings"] + records["extension"] if r["id"] == UNION
    ]
    scene = trimesh.load_scene(model, process=False)
    parts = {}
    for group, (a, b) in row["faces"].items():
        enu = scene.geometry[group].triangles[a:b, :, [0, 2, 1]].astype("f")
        enu[:, :, 1] *= -1
        parts[group] = enu * 100
    all_faces = np.concatenate(list(parts.values()))
    base = face_keys(parts.pop("Foundations"))
    outer = np.concatenate(list(parts.values()))
    target = face_keys(outer)
    if target & base or target.total() != 272 or base.total() != 72:
        raise ValueError("Unexpected Union Castle House face ranges")
    lo, hi = all_faces.min((0, 1)), all_faces.max((0, 1))
    found = Counter()
    retained = Counter()
    files = []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    OUT.mkdir(exist_ok=True, parents=True)
    for item in manifest["files"]:
        path = DATA / item["file"]
        if digest(path) != item["sha256"]:
            raise ValueError(f"Damaged v2 input {path}")
        data = path.read_bytes()
        xyz = array(data, "Vertices").reshape(-1, 3, 3)
        retained.update(face_keys(xyz[matching(xyz, base, lo, hi)]))
        matched = matching(xyz, target, lo, hi)
        if matched:
            found.update(face_keys(xyz[matched]))
            files.append(subtract(item, xyz, data, matched))
    if found != target or retained != base:
        raise ValueError("Missing or ambiguous v2 face matches")
    summary = {
        "model": MODEL,
        "id": UNION,
        "units": "cm",
        "foundations_retained": base.total(),
        "removed": found.total(),
        "triangles": sum(i["triangles"] for i in files),
        "files": files,
    }
    (OUT / "manifest.json").write_text(json.dumps(summary, indent=2) + "\n")
    print("Removed", found.total(), "triangles from", len(files), "assets")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
