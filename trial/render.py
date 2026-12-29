"""Run inside Blender with factory settings."""
import hashlib
import json
import sys
from pathlib import Path

import bpy

root = Path(sys.argv[-1])
glb = root / "wall.glb"
digest = hashlib.sha256(glb.read_bytes()).hexdigest()
if digest != json.loads((root / "manifest.json").read_text())["glb_hash"]:
    raise ValueError("stale asset")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(glb))
scene = bpy.context.scene
mesh, = [o for o in scene.objects if o.type == "MESH"]
mat = bpy.data.materials.new("wall")
mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (.72,.72,.72,1)
mesh.data.materials.clear()
mesh.data.materials.append(mat)
scene.world = bpy.data.worlds.new("neutral")
scene.world.color = (.025,)*3
bpy.ops.object.light_add(type="AREA", location=(6,-8,1.5), rotation=(1.57079632679,0,0))
light = bpy.context.object.data
light.energy = 1800
light.size = 10
bpy.ops.object.camera_add(location=(6,-22,1.5), rotation=(1.57079632679,0,0))
scene.camera = bpy.context.object
scene.camera.data.type = "ORTHO"
scene.camera.data.ortho_scale = 20
r = scene.render
r.engine = "CYCLES"
c = scene.cycles
c.device = "CPU"
c.samples = 32
c.seed = 0
c.use_adaptive_sampling = c.use_denoising = False
r.resolution_x, r.resolution_y, r.resolution_percentage = 1024,768,100
r.film_transparent = False
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.image_settings.color_depth = "8"
r.filepath = str(root / "south.png")
v = scene.view_settings
v.view_transform = "Standard"
v.look = "None"
v.exposure, v.gamma = 0,1
(root / "settings.json").write_text(json.dumps(dict(
    glb=digest, blender=bpy.app.version_string, build=bpy.app.build_hash.decode(),
    engine=r.engine, device=c.device, samples=c.samples, seed=c.seed,
    adaptive=c.use_adaptive_sampling, denoise=c.use_denoising,
    view=v.view_transform, look=v.look, exposure=v.exposure, gamma=v.gamma,
    display=scene.display_settings.display_device, world=list(scene.world.color),
    light=[6,-8,1.5,"+Y",light.size,light.energy], base_rgb=[.72]*3,
    eye=[6,-22,1.5], target=[6,0,1.5], span=20, resolution=[1024,768]),indent=2))
bpy.ops.render.render(write_still=True)
