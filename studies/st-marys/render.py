"""Headless Blender renders from the actual exchange file."""

import sys
from math import radians
from pathlib import Path

import bpy
from mathutils import Vector

root = Path(__file__).parent
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root / "st-marys.glb"))
scene = bpy.context.scene
points = []
for obj in scene.objects:
    if obj.type != "MESH":
        continue
    points.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
    mat = bpy.data.materials.new("ashlar")
    tree = mat.node_tree
    color = tree.nodes.new("ShaderNodeVertexColor")
    color.layer_name = obj.data.color_attributes[0].name
    bsdf = tree.nodes.get("Principled BSDF")
    tree.links.new(color.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for face in obj.data.polygons:
        face.use_smooth = False
bpy.ops.mesh.primitive_plane_add(size=900, location=(25, 0, -0.045))
ground = bpy.data.materials.new("Ground")
ground.diffuse_color = (0.61, 0.65, 0.60, 1)
bpy.context.object.data.materials.append(ground)
scene.world = bpy.data.worlds.new("Sky")
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.64, 0.75, 1, 1)
bg.inputs["Strength"].default_value = 0.52
bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.data.energy = 3.4
sun.data.angle = radians(5)
sun.data.color = (1, 0.88, 0.69)
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.type = "ORTHO"
cam.data.clip_end = 1000
r = scene.render
r.engine = "CYCLES"
scene.cycles.samples = 10
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
r.resolution_percentage = 100
r.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
views = {
    "south": ((0.51, -1, 0.42), 1400, 1350, None),
    "west": ((-1, -0.51, 0.21), 1200, 1380, None),
    "belfry": ((-0.48, -1, 0.09), 1000, 1200, ((5.25, -10.4, 27), 19)),
    "east": ((1, -0.5, 0.17), 1250, 1040, ((33, -1, 12), 56)),
}
for key in sys.argv[sys.argv.index("--") + 1 :]:
    vector, w, h, detail = views[key]
    sun.rotation_euler = (
        Vector((-0.65 if vector[0] > 0 else 0.78, 1, -1.35))
        .to_track_quat("-Z", "Y")
        .to_euler()
    )
    r.resolution_x, r.resolution_y = w, h
    normal = Vector(vector).normalized()
    rot = (-normal).to_track_quat("-Z", "Y")
    cam.rotation_euler = rot.to_euler()
    if detail:
        target = Vector(detail[0])
        width = detail[1]
    else:
        axes = [rot @ Vector(axis) for axis in [(1, 0, 0), (0, 1, 0)]]
        extents = [[v.dot(a) for v in points] for a in axes]
        target = sum(
            (axis * ((min(p) + max(p)) / 2) for axis, p in zip(axes, extents)), Vector()
        )
        width = (
            max((max(p) - min(p)) * factor for p, factor in zip(extents, [1, w / h]))
            * 1.14
        )
    cam.location = target + normal * 150
    cam.data.ortho_scale = width * max(1, h / w)
    r.filepath = str(root / (key + ".png"))
    bpy.ops.render.render(write_still=True)
