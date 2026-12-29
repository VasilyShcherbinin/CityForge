"""Check raw FBX buffers before an importer changes handedness or units."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from io_scene_fbx.parse_fbx import parse


def child(node, key):
    (result,) = [e for e in node.elems if e.id == key]
    return result


def data(node, key):
    return np.asarray(child(node, key).props[0])


def layer(mesh, name, values, index, width, n):
    item = child(mesh, name)
    table = data(item, values).reshape(-1, width)
    idx = data(item, index)
    if (
        len(idx) != n
        or idx.min() < 0
        or idx.max() >= len(table)
        or not np.isfinite(table).all()
    ):
        raise ValueError(name)
    return table[idx]


folder = Path(sys.argv[-1]).resolve()
manifest = json.loads((folder / "manifest.json").read_text())
count = 0
for item in manifest["files"]:
    path = folder / item["file"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
        raise ValueError(path)
    root = parse(str(path))[0]
    props = child(child(root, b"GlobalSettings"), b"Properties70")
    (unit,) = [e.props[-1] for e in props.elems if e.props[0] == b"UnitScaleFactor"]
    np.testing.assert_allclose(unit, 1)
    mesh = child(child(root, b"Objects"), b"Geometry")
    xyz = data(mesh, b"Vertices").reshape(-1, 3) / 100
    np.testing.assert_allclose([xyz.min(0), xyz.max(0)], item["bounds_m"], atol=0.002)
    n = 3 * item["triangles"]
    ids = np.arange(n)
    ids[2::3] = ~ids[2::3]
    np.testing.assert_array_equal(data(mesh, b"PolygonVertexIndex"), ids)
    colors = layer(mesh, b"LayerElementColor", b"Colors", b"ColorIndex", 4, n)
    np.testing.assert_allclose(colors[:, :3].mean(0), item["mean_rgb"], atol=0.00001)
    uv = layer(mesh, b"LayerElementUV", b"UV", b"UVIndex", 2, n)
    if len(xyz) != n or not np.ptp(uv, axis=0).all():
        raise ValueError(path)
    count += n // 3
    print(path.name, count, flush=True)
if count != manifest["triangles"]:
    raise ValueError(count)
