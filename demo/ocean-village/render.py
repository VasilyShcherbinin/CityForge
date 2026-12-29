"""Render the district from the River Itchen and within the basin."""

import argparse
import json
import sys
from hashlib import sha256
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from surfaces import surface_roles, weather

ROOT = Path(__file__).resolve().parents[2]
VIEWS = {
    "admirals": ((-51, 45, 13), (-127, 92, 17), 38),
    "quay": ((-75, 10, 12), (-161, 15, 16), 34),
    "cinema": ((-133, -104, 12), (-186, -91, 8), 37),
    "campus": ((-40, -426, 308), (-291, -309, 11), 32),
    "towers": ((12, -17, 72), (-132, 90, 39), 38),
    "savannah": ((-279, -58, 62), (-212, 5, 10), 42),
    "museum": ((-261, 254, 24), (-182, 273, 6), 36),
    "exhibit": ((-141, 257, 17), (-152, 279, 9), 28),
    "aerial": ((520, -93, 451), (-64, 8, 14), 61),
    "harbour": ((43, -39, 5), (-114, 18, 25), 34),
    "sunset": ((182, -104, 49), (-90, 24, 16), 41),
}


def material(obj, evening):
    roles, slots = surface_roles(obj)
    obj.data.materials.clear()
    for role in roles:
        shade(obj, evening, role)
    if slots is not None:
        obj.data.polygons.foreach_set("material_index", slots)


def shade(obj, evening, role):
    name = obj.name
    mat = bpy.data.materials.new(name + "_" + role)
    obj.data.materials.append(mat)
    tree = mat.node_tree
    node = tree.nodes.new
    link = tree.links.new
    shader = tree.nodes.get("Principled BSDF").inputs
    col = node("ShaderNodeVertexColor")
    col.layer_name = obj.data.color_attributes[0].name
    link(col.outputs[0], shader["Base Color"])
    shader["Roughness"].default_value = 0.69
    if role != "plain":
        weather(tree, shader, col.outputs[0], role)
    if name == "Glass" and evening:
        random = node("ShaderNodeNewGeometry")
        lit = node("ShaderNodeMath")
        lit.operation = "GREATER_THAN"
        lit.inputs[1].default_value = 0.918
        link(random.outputs["Random Per Island"], lit.inputs[0])
        shader["Emission Color"].default_value = (1.6, 0.65, 0.22, 1)
        link(lit.outputs[0], shader["Emission Strength"])
    if name == "Balustrades":
        shader["Alpha"].default_value = 0.22
        shader["Roughness"].default_value = 0.09
        shader["Metallic"].default_value = 0.66
    if name == "Boats":
        shader["Roughness"].default_value = 0.26
    if name == "Water":
        shader["Roughness"].default_value = 0.105
        shader["IOR"].default_value = 1.333
        shader["Metallic"].default_value = 0.055 if evening else 0.15
        coords = node("ShaderNodeTexCoord")
        scale = node("ShaderNodeVectorMath")
        scale.operation = "MULTIPLY"
        scale.inputs[1].default_value = (1.7, 0.6, 1)
        link(coords.outputs["Object"], scale.inputs[0])
        noise = node("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 1.8
        noise.inputs["Detail"].default_value = 3
        link(scale.outputs[0], noise.inputs[0])
        bump = node("ShaderNodeBump")
        link(noise.outputs[0], bump.inputs["Height"])
        bump.inputs["Distance"].default_value = 0.056
        bump.inputs["Strength"].default_value = 0.48
        link(bump.outputs[0], shader["Normal"])
        ramp = node("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (0.003, 0.027, 0.031, 1)
        ramp.color_ramp.elements[1].color = (0.006, 0.085, 0.083, 1)
        link(noise.outputs[0], ramp.inputs[0])
        link(ramp.outputs[0], shader["Base Color"])


def prepare(args, view):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    if args.gpu:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use = d.type == "METAL"
        if not any(d.use for d in prefs.devices):
            raise RuntimeError("Metal unavailable")
        s.cycles.device = "GPU"
    bpy.ops.import_scene.gltf(filepath=str(args.source.resolve()))
    for obj in s.objects:
        if obj.type == "MESH":
            material(obj, view == "sunset")
            if view in args.aspects and obj.name == "Gardens":
                # Procedural trees share the garden mesh and can mask the frontage.
                obj.hide_render = True
    if view == "national_oceanography_centre":
        # This long-lens camera is outside the map. Continue the water under
        # the foreground so that the finite survey boundary does not float.
        bpy.ops.mesh.primitive_plane_add(size=3200, location=(0, 0, -0.1))
        bpy.context.object.data.materials.append(s.objects["Water"].data.materials[0])
    evening = view == "sunset"
    world = s.world = bpy.data.worlds.new("Marina sky")
    tree = world.node_tree
    sky = tree.nodes.new("ShaderNodeTexEnvironment")
    file = "qwantani_sunset_puresky" if evening else "kloppenheim_01_puresky"
    sky.image = bpy.data.images.load(str(ROOT / "runs/skies" / (file + "_2k.hdr")))
    mapping = tree.nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value[1] = 0.08
    mapping.inputs["Rotation"].default_value[2] = 2.89 if evening else -2.42
    coords = tree.nodes.new("ShaderNodeTexCoord")
    tree.links.new(coords.outputs["Generated"], mapping.inputs[0])
    tree.links.new(mapping.outputs[0], sky.inputs[0])
    bg = tree.nodes.get("Background")
    tree.links.new(sky.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 0.43 if evening else 0.48
    if not evening:
        bpy.ops.object.light_add(type="SUN")
        light = bpy.context.object
        light.rotation_euler = (
            Vector((-0.65, 0.79, -0.74)).to_track_quat("-Z", "Y").to_euler()
        )
        light.data.energy = 4.5
        light.data.color = (1, 0.86, 0.71)
        light.data.angle = 0.025
    if args.survey and not args.pack:
        s.render.use_persistent_data = True
    return s


def capture(args, view, s):
    pos, target, lens = VIEWS[view]
    if not s.camera:
        bpy.ops.object.camera_add(location=pos)
        s.camera = bpy.context.object
    cam = s.camera
    cam.location = pos
    cam.data.clip_end = 3500
    cam.data.lens = lens
    cam.rotation_euler = (
        (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    s.cycles.samples = args.samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 5
    s.cycles.sample_clamp_indirect = 5
    s.cycles.adaptive_threshold = 0.018
    s.render.resolution_x = args.width
    s.render.resolution_y = round(args.width * args.aspects.get(view, 0.58))
    s.render.resolution_percentage = 100
    s.view_settings.look = "AgX - Medium High Contrast"
    if view in args.aspects or view in (
        "admirals",
        "quay",
        "towers",
        "campus",
        "savannah",
        "cinema",
    ):
        s.render.image_settings.file_format = "JPEG"
        s.render.image_settings.quality = 94
    s.render.filepath = str(args.out.resolve() / (view + s.render.file_extension))
    if args.pack:
        bpy.context.preferences.filepaths.file_preview_type = "NONE"
        bpy.ops.file.pack_all()
        s.render.filepath = "//" + view + s.render.file_extension
        for area in bpy.context.screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
        bpy.ops.wm.save_as_mainfile(
            filepath=str(args.out.resolve() / (view + ".blend")), compress=True
        )
    else:
        bpy.ops.render.render(write_still=True)


parser = argparse.ArgumentParser()
parser.add_argument("--source", type=Path, default=Path("runs/ocean/model.glb"))
parser.add_argument("--out", type=Path, default=Path("runs/ocean"))
parser.add_argument("--width", type=int, default=2160)
parser.add_argument("--samples", type=int, default=64)
parser.add_argument("--gpu", action="store_true")
parser.add_argument("--pack", action="store_true")
parser.add_argument("--survey", type=Path)
parser.add_argument("views", nargs="*")
opts = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
opts.aspects = {}
if opts.survey:
    for name, camera in json.loads(opts.survey.read_text()).items():
        if not name.isidentifier() or name in VIEWS:
            parser.error("Invalid survey camera name")
        VIEWS[name] = camera["eye"], camera["target"], camera["lens"]
        opts.aspects[name] = camera["aspect"]
if not opts.views:
    opts.views = list(opts.aspects)
if not opts.views or any(v not in VIEWS for v in opts.views):
    parser.error("Expected one or more known views")
opts.out.mkdir(exist_ok=True, parents=True)
scene = None
for key in opts.views:
    # Survey cameras share the same landscape visibility, lighting and GLB.
    if scene is None or opts.pack or key not in opts.aspects:
        scene = prepare(opts, key)
    capture(opts, key, scene)
    if key not in opts.aspects:
        scene = None

if opts.survey and not opts.pack and set(opts.views) <= set(opts.aspects):

    def digest(path):
        return sha256(path.read_bytes()).hexdigest()

    manifest = {
        "model": digest(opts.source),
        "cameras": digest(opts.survey),
        "frames": {k: digest(opts.out / (k + ".jpg")) for k in opts.views},
    }
    (opts.out / "frames.json").write_text(json.dumps(manifest, indent=2) + "\n")
