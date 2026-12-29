"""Executed by the pinned Blender interpreter only."""

import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

root, out = map(Path, sys.argv[-2:])
if bpy.app.build_hash != b"6dba84d904e6":
    raise RuntimeError("unexpected Blender build")
if (
    hashlib.sha256((root / "asset.glb").read_bytes()).hexdigest()
    != json.loads((root / "manifest.json").read_text())["glb_hash"]
):
    raise RuntimeError("stale asset")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root / "asset.glb"))
scene = bpy.context.scene
mat = bpy.data.materials.new("limestone")
mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (
    0.72,
    0.72,
    0.72,
    1,
)
for obj in list(scene.objects):
    if obj.type == "MESH":
        obj.data.materials.clear()
        obj.data.materials.append(mat)
scene.world = bpy.data.worlds.new("neutral")
scene.world.color = (0.025,) * 3
for location, power, size in [((-6, -10, 19), 6200, 8), ((19, -4, 12), 1600, 10)]:
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.rotation_euler = (
        (Vector((6, 4, 4.5)) - light.location).to_track_quat("-Z", "Y").to_euler()
    )
    light.data.energy = power
    light.data.size = size
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.type = "ORTHO"
r = scene.render
r.engine = "CYCLES"
c = scene.cycles
c.device = "CPU"
c.samples = 32
c.seed = 0
c.use_adaptive_sampling = c.use_denoising = False
r.resolution_percentage = 100
r.film_transparent = False
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.image_settings.color_depth = "8"
v = scene.view_settings
v.view_transform = "Standard"
v.look = "None"
v.exposure, v.gamma = 0, 1
for view in json.loads((root / "inputs/cameras.json").read_text())["cameras"]:
    eye = Vector(view["eye"])
    back = (eye - Vector(view["target"])).normalized()
    right = Vector(view["up"]).cross(back).normalized()
    cam.matrix_world = Matrix((right, back.cross(right), back)).transposed().to_4x4()
    cam.location = eye
    cam.data.ortho_scale = view["horizontal_span_m"]
    r.resolution_x, r.resolution_y = view["resolution"]
    r.filepath = str(out / (view["id"] + ".png"))
    bpy.ops.render.render(write_still=True)
