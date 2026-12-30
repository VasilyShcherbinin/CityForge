"""Blender 5.3 background exporter. One FBX per region, surface and chunk."""

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "demo/ocean-village"))
from surfaces import RULES, surface_roles

LIMIT = 140000
DIRECT = {
    "Water": "water",
    "Grass": "grass",
    "Land": "ground",
    "Gardens": "garden",
    "Boats": "boats",
    "Pontoons": "pier",
    "Itchen_Bridge": "bridge",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(data, field, width, dtype=np.float32):
    a = np.empty((len(data), width), dtype)
    data.foreach_get(field, a.ravel())
    return a


def split_mesh(obj, owners):
    mesh = obj.data
    if len(mesh.loops) != 3 * len(mesh.polygons):
        raise ValueError(f"Expected triangles in {obj.name}")
    xyz = read(mesh.vertices, "co", 3)
    if not np.allclose(obj.matrix_world, np.eye(4)):
        matrix = np.array(obj.matrix_world)
        xyz = (xyz @ matrix[:3, :3].T + matrix[:3, 3]).astype(np.float32)
    indices = read(mesh.loops, "vertex_index", 1, np.int32).reshape(-1, 3)
    colors = mesh.color_attributes[0]
    rgba = read(colors.data, "color", 4)
    tri = xyz[indices]
    rgb = rgba[indices] if colors.domain == "POINT" else rgba.reshape(-1, 3, 4)
    centres = tri.mean(axis=1)
    # Keep whole buildings, including their foundations, in a single region.
    pilot = (abs(centres[:, 0]) < 480) & (abs(centres[:, 1]) < 460)
    for start, end, inside in owners.get(obj.name, []):
        pilot[start:end] = inside
    if obj.name == "Water":
        pilot[:] = True
    names, slot = surface_roles(obj)
    for i, name in enumerate(names):
        for flag, zone in [(True, "Marina"), (False, "Outer")]:
            mask = pilot == flag
            if slot is not None:
                mask &= slot == i
            if mask.any():
                yield (zone, DIRECT.get(obj.name, name)), (tri[mask], rgb[mask])


def texture_coordinates(tri, role):
    # Project vertical walls along their horizontal tangent, roofs onto XY.
    u = tri[:, 1] - tri[:, 0]
    v = tri[:, 2] - tri[:, 0]
    normal = np.cross(u, v)
    norm = np.linalg.norm(normal, axis=1)
    tangent = np.column_stack((-normal[:, 1], normal[:, 0]))
    tangent /= np.maximum(1.0e-12, np.linalg.norm(tangent, axis=1, keepdims=True))
    uv = tri[:, :, :2].copy()
    wall = abs(normal[:, 2]) < norm * 0.65
    uv[wall, :, 0] = np.einsum("ijk,ik->ij", tri[wall, :, :2], tangent[wall])
    uv[wall, :, 1] = tri[wall, :, 2]
    module = RULES["modules"].get(role)
    uv /= [module["width"] * 8, module["height"] * 16] if module else [4, 4]
    uv -= np.floor(uv[:, 0:1])
    return uv.astype(np.float32)


def export_piece(path, tri, rgba, role, *, surface_uv=None, extra_uvs=None):
    mesh = bpy.data.meshes.new(path.stem)
    obj = bpy.data.objects.new(path.stem, mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    count = len(tri) * 3
    mesh.vertices.add(count)
    mesh.vertices.foreach_set("co", (tri * 100).astype(np.float32).ravel())
    mesh.loops.add(count)
    mesh.loops.foreach_set("vertex_index", np.arange(count, dtype=np.int32))
    mesh.polygons.add(len(tri))
    mesh.polygons.foreach_set("loop_start", np.arange(0, count, 3, dtype=np.int32))
    mesh.update(calc_edges=True)
    uv = mesh.uv_layers.new(name="Surface", do_init=False)
    if surface_uv is None:
        surface_uv = texture_coordinates(tri, role)
    elif surface_uv.size != count * 2 or not np.isfinite(surface_uv).all():
        raise ValueError("Invalid surface coordinates")
    uv.data.foreach_set("uv", surface_uv.astype(np.float32, copy=False).ravel())
    for label, coords in (extra_uvs or {}).items():
        if coords.shape != (len(tri), 3, 2) or not np.isfinite(coords).all():
            raise ValueError(label)
        layer = mesh.uv_layers.new(name=label, do_init=False)
        layer.data.foreach_set("uv", coords.astype(np.float32).ravel())
    color = mesh.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="POINT")
    color.data.foreach_set("color", rgba.ravel())
    mesh.update()
    if mesh.validate(verbose=False):
        raise ValueError("Invalid topology " + path.name)
    status = bpy.ops.export_scene.fbx(
        filepath=str(path),
        use_selection=True,
        axis_forward="-Y",
        axis_up="Z",
        global_scale=1,
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_UNITS",
        use_space_transform=False,
        bake_space_transform=False,
        colors_type="LINEAR",
        use_mesh_modifiers=False,
        mesh_smooth_type="FACE",
        bake_anim=False,
        add_leaf_bones=False,
    )
    if "FINISHED" not in status:
        raise RuntimeError(path)
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(mesh)
    return {
        "file": path.name,
        "role": role,
        "triangles": len(tri),
        "sha256": digest(path),
        "bounds_m": np.round(
            np.array([tri.min(axis=(0, 1)), tri.max(axis=(0, 1))], float), 4
        ).tolist(),
        "mean_rgb": rgba[:, :, :3].mean(axis=(0, 1), dtype=float).round(5).tolist(),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("build", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    source = args.build / "model.glb"
    report = json.loads((args.build / "report.json").read_text())
    if digest(source) != report["glb_sha256"] or report["errors"]:
        raise ValueError("Unverified source")
    args.out.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source.resolve()))
    owners = defaultdict(list)
    rows = report["buildings"] + report.get("extension", [])
    for r in rows:
        x, y = r["target"]
        for name, (a, b) in r["faces"].items():
            owners[name].append((a, b, abs(x) < 480 and abs(y) < 460))
    pool = defaultdict(list)
    for obj in list(bpy.context.scene.objects):
        if obj.type == "MESH":
            for key, piece in split_mesh(obj, owners):
                pool[key].append(piece)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    files = []
    for zone, role in sorted(pool):
        parts = pool.pop((zone, role))
        xyz, rgba = [np.concatenate(group) for group in zip(*parts, strict=True)]
        for j, start in enumerate(range(0, len(xyz), LIMIT)):
            path = args.out / f"CF_{zone}_{role}_{j:02}.fbx"
            piece = export_piece(
                path, xyz[start : start + LIMIT], rgba[start : start + LIMIT], role
            )
            files.append(dict(piece, zone=zone))
            print(path.name, len(files), flush=True)
    if sum(row["triangles"] for row in files) != report["triangles"]:
        raise ValueError("Triangle accounting")
    info = {
        "model": report["glb_sha256"],
        "buildings": len(rows),
        "triangles": report["triangles"],
        "origin_bng_m": report["origin_bng"],
        "units": "cm",
        "files": files,
    }
    (args.out / "manifest.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    main()
