"""Render a CityForge architectural GLB without modifying the study."""

import argparse
import json
import sys
from hashlib import sha256
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import street
from assets import verify
from materials import ROOT, dress, scanned

SKIES = {
    "overcast": ("kloofendal_overcast_puresky", 0.47, 0.62),
    "golden": ("qwantani_sunset_puresky", 1.32, 0.47),
    "rain": ("kloppenheim_01_puresky", -2.42, 0.35),
}


def environment(scene, style):
    world = bpy.data.worlds.new("Sky")
    scene.world = world
    tree = world.node_tree
    sky, angle, strength = SKIES[style]
    tex = tree.nodes.new("ShaderNodeTexEnvironment")
    tex.image = bpy.data.images.load(str(ROOT / "runs/skies" / (sky + "_2k.hdr")))
    mapping = tree.nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value[2] = angle
    coords = tree.nodes.new("ShaderNodeTexCoord")
    tree.links.new(coords.outputs["Generated"], mapping.inputs[0])
    tree.links.new(mapping.outputs[0], tex.inputs[0])
    bg = tree.nodes.get("Background")
    tint = tree.nodes.new("ShaderNodeHueSaturation")
    tint.inputs["Saturation"].default_value = 0.79 if style == "golden" else 0.96
    tree.links.new(tex.outputs[0], tint.inputs["Color"])
    skycolor = tree.nodes.new("ShaderNodeMixRGB")
    skycolor.blend_type = "MULTIPLY"
    skycolor.inputs[0].default_value = 1
    skycolor.inputs[2].default_value = (
        (0.6, 0.75, 1.12, 1) if style == "rain" else (1, 1, 1, 1)
    )
    tree.links.new(tint.outputs[0], skycolor.inputs[1])
    tree.links.new(skycolor.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength


def render(args, style):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    if args.gpu:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use = d.type == "METAL"
        if not any(d.use for d in prefs.devices):
            raise RuntimeError("Metal unavailable")
        scene.cycles.device = "GPU"
    source = Path(args.source).resolve()
    if (
        sha256(source.read_bytes()).hexdigest()
        != json.loads((ROOT / "demo/architecture/bargate.json").read_text())[
            "glb_sha256"
        ]
    ):
        raise ValueError("expected unedited Bargate from the studio")
    bpy.ops.import_scene.gltf(filepath=str(source))
    scene_objects = [o for o in scene.objects if o.type == "MESH"]
    wet = style == "rain"
    if style != "original":
        dress(scene_objects, wet, wet)
    bpy.ops.mesh.primitive_plane_add(size=190, location=(8, 0, -0.025))
    plane = bpy.context.object
    plane.name = "Street"
    if style == "original":
        from materials import simple

        plane.data.materials.append(simple("Ground", (0.40, 0.43, 0.43)))
        environment(scene, "overcast")
    else:
        mat = scanned("Setts", "cobblestone_04", wet, ground=True)
        plane.data.materials.append(mat)
        for loop in plane.data.uv_layers.active.data:
            loop.uv *= 190 / 6.7
        environment(scene, style)
        street.build(style)
    bpy.ops.object.camera_add(location=(2.4, -26.2, 1.56))
    cam = scene.camera = bpy.context.object
    cam.data.type = "PERSP"
    cam.data.lens = 34
    cam.data.shift_y = 0.062
    cam.data.clip_end = 500
    cam.rotation_euler = (
        (Vector((8.12, 0, 3.4)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = 26
    cam.data.dof.aperture_fstop = 6.3
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.sample_clamp_indirect = 6
    scene.cycles.adaptive_threshold = 0.025
    r = scene.render
    r.resolution_x = args.width
    r.resolution_y = round(args.width * 2 / 3)
    r.resolution_percentage = 100
    r.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = {
        "original": 0.0,
        "overcast": 0.0,
        "rain": 0.25,
        "golden": -0.16,
    }[style]
    r.filepath = str(Path(args.out).resolve() / (style + ".png"))
    Path(args.out).mkdir(exist_ok=True, parents=True)
    if args.pack:
        bpy.context.preferences.filepaths.file_preview_type = "NONE"
        bpy.ops.file.pack_all()
        scene.render.filepath = "//" + style + ".png"
        for area in bpy.context.screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
        bpy.ops.wm.save_as_mainfile(
            filepath=str(Path(args.out).resolve() / (style + ".blend")), compress=True
        )
    else:
        bpy.ops.render.render(write_still=True)


parser = argparse.ArgumentParser()
parser.add_argument("--source", default="runs/studio-release/bargate/model.glb")
parser.add_argument("--pack", action="store_true")
parser.add_argument("--gpu", action="store_true")
parser.add_argument("--width", type=int, default=1800)
parser.add_argument("--samples", type=int, default=64)
parser.add_argument("--out", default="runs/photos")
parser.add_argument("styles", nargs="+", choices=[*SKIES, "original"])
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
verify()
for style in args.styles:
    render(args, style)
