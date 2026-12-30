"""Run in Unreal's Python console, or use --check with ordinary Python."""

import hashlib
import json
import math
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "Data"
ROUGHNESS = {
    "water": 0.13,
    "glass": 0.2,
    "paint": 0.46,
    "boats": 0.34,
    "brick": 0.84,
    "asphalt": 0.92,
    "grass": 0.96,
}


def check(folder=DATA, full=False):
    manifest = json.loads((folder / "manifest.json").read_text())
    maps = json.loads((folder / "textures.json").read_text())
    files = manifest["files"]
    if (
        manifest["units"] != "cm"
        or sum(x["triangles"] for x in files) != manifest["triangles"]
    ):
        raise ValueError("Invalid units or triangle total")
    selected = [f for f in files if full or f["zone"] == "Marina"]
    if not selected or (full and not any(f["zone"] == "Outer" for f in files)):
        raise ValueError("Full import requires the Southampton archive")
    seen = set()
    for item in selected + list(maps.values()):
        name = item["file"]
        if name in seen or not re.fullmatch(r"[A-Za-z0-9_]+\.(fbx|png)", name):
            raise ValueError(name)
        seen.add(name)
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError("Damaged file " + name)
    print(
        "Verified",
        len(selected),
        "meshes,",
        sum(x["triangles"] for x in selected),
        "triangles,",
        len(maps),
        "maps",
    )
    return selected, maps


def set_props(obj, **options):
    for key, value in options.items():
        obj.set_editor_property(key, value)
    return obj


def load_asset(ue, path, item, mesh=False, folder=DATA):
    source = folder / item["file"]
    task = set_props(
        ue.AssetImportTask(),
        filename=str(source),
        destination_path=path,
        destination_name=source.stem,
        automated=True,
        replace_existing=False,
        save=True,
    )
    if mesh:
        options = set_props(
            ue.FbxImportUI(),
            automated_import_should_detect_type=False,
            mesh_type_to_import=ue.FBXImportType.FBXIT_STATIC_MESH,
            import_mesh=True,
            import_as_skeletal=False,
            import_textures=False,
            import_materials=False,
            import_animations=False,
        )
        set_props(
            options.get_editor_property("static_mesh_import_data"),
            combine_meshes=True,
            auto_generate_collision=False,
            generate_lightmap_u_vs=False,
            vertex_color_import_option=ue.VertexColorImportOption.REPLACE,
            convert_scene=False,
            convert_scene_unit=False,
            transform_vertex_to_absolute=True,
            import_uniform_scale=1.0,
        )
        task.set_editor_property("options", options)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    kind = ue.StaticMesh if mesh else ue.Texture2D
    assets = [a for a in task.get_objects() if isinstance(a, kind)]
    if len(assets) != 1:
        raise RuntimeError("Check Output Log for " + source.name)
    asset = assets[0]
    if mesh:
        box = asset.get_bounding_box()
        bounds = [[p.x, p.y, p.z] for p in (box.min, box.max)]
        lo, hi = item["bounds_m"]
        expected = [[lo[0], -hi[1], lo[2]], [hi[0], -lo[1], hi[2]]]
        for actual, want in zip(bounds, expected):
            if any(abs(a - 100 * b) > 2 for a, b in zip(actual, want)):
                raise ValueError(
                    f"{source.name} bounds {bounds} cm, expected {expected} m. Check legacy FBX conversion."
                )
    return asset


def material(ue, path, role, texture):
    lib = ue.MaterialEditingLibrary
    mat = ue.AssetToolsHelpers.get_asset_tools().create_asset(
        "M_CF_" + role, path, ue.Material, ue.MaterialFactoryNew()
    )
    set_props(mat, two_sided=True)

    def node(kind, x, y):
        return lib.create_material_expression(mat, kind, x, y)

    color = node(ue.MaterialExpressionVertexColor, -700, 0)
    if texture:
        sample = set_props(
            node(ue.MaterialExpressionTextureSample, -700, 240), texture=texture
        )
        mult = node(ue.MaterialExpressionMultiply, -300, 0)
        if not (
            lib.connect_material_expressions(color, "", mult, "A")
            and lib.connect_material_expressions(sample, "RGB", mult, "B")
        ):
            raise RuntimeError("Texture graph " + role)
        color = mult
    rough = set_props(
        node(ue.MaterialExpressionConstant, -300, 480), r=ROUGHNESS.get(role, 0.73)
    )
    for expr, prop in [
        (color, ue.MaterialProperty.MP_BASE_COLOR),
        (rough, ue.MaterialProperty.MP_ROUGHNESS),
    ]:
        if not lib.connect_material_property(expr, "", prop):
            raise RuntimeError("Material graph " + role)
    lib.recompile_material(mat)
    ue.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def build(full=False, name=None):
    import unreal as ue

    files, maps = check(DATA, full)
    name = name or ("Southampton" if full else "Marina")
    if not re.fullmatch("[A-Za-z][A-Za-z0-9_]*", name):
        raise ValueError(name)
    path = "/Game/CityForge/" + name
    if ue.EditorAssetLibrary.does_directory_exist(path):
        raise ValueError("Use a new name for this build")
    if ue.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError("Save your current map first")
    level = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    if not level.new_level(path + "/L_" + name):
        raise RuntimeError("Unable to create level")
    materials = {}
    for item in files:
        role = item["role"]
        mesh = load_asset(ue, path + "/Meshes", item, True)
        if role not in materials:
            tex = (
                load_asset(ue, path + "/Textures", maps[role]) if role in maps else None
            )
            materials[role] = material(ue, path + "/Materials", role, tex)
        actor = actors.spawn_actor_from_object(mesh, ue.Vector(0, 0, 0))
        actor.static_mesh_component.set_material(0, materials[role])
        actor.set_actor_label(Path(item["file"]).stem)

    def spawn(kind, z, rotation):
        return actors.spawn_actor_from_class(kind, ue.Vector(0, 0, z), rotation)

    sun = spawn(ue.DirectionalLight, 30000, ue.Rotator(pitch=-38, yaw=-30, roll=0))
    light = sun.get_component_by_class(ue.DirectionalLightComponent)
    light.set_mobility(ue.ComponentMobility.MOVABLE)
    light.set_intensity(8)
    set_props(light, atmosphere_sun_light=True)
    spawn(ue.SkyAtmosphere, 0, ue.Rotator())
    sky = spawn(ue.SkyLight, 31000, ue.Rotator()).get_component_by_class(
        ue.SkyLightComponent
    )
    sky.set_mobility(ue.ComponentMobility.MOVABLE)
    sky.recapture_sky()
    views = [
        ("Hotel", (-24, 112, 25), (-102, 37, 14)),
        ("Basin", (42, 5, 4), (-89, 13, 12)),
    ]
    views += [
        ("Terminus", (-444, -299, 4.2), (-420, -364, 6.7)),
        ("SouthWestern", (-500, -160, 4.7), (-459, -197, 15)),
    ]
    if full:
        views += [
            ("SolentSky", (-214, -300, 4.4), (-198, -277, 9)),
            ("Wyndham", (-1573, -1378, 11), (-1533, -1410, 16)),
            ("Stadium", (134, -993, 231), (-38, -1150, 8)),
            ("StadiumEast", (84, -1157, 6), (45, -1157, 12)),
            ("Tudor", (-1072, -449, 11), (-1090, -445, 13)),
            ("Victoria", (760.68, -211.24, 14.23), (749.29, -219.36, 14.11)),
            ("PearTree", (1100, -940, 31), (1134, -961, 32)),
            ("Portcullis", (-536, -176, 4.6), (-543, -144, 7.7)),
            ("StMarys", (-243, -666, 124), (-338, -826, 20)),
            ("Centre", (-712, -387, 524), (-1185, -892, 10)),
        ]
    for label, eye, target in views + [("Marina", (248, 177, 173), (7, 11, 7))]:
        pos = ue.Vector(*(100 * x for x in eye))
        x, y, z = [b - a for a, b in zip(eye, target)]
        rot = ue.Rotator(
            pitch=math.degrees(math.atan2(z, math.hypot(x, y))),
            yaw=math.degrees(math.atan2(y, x)),
            roll=0,
        )
        camera = actors.spawn_actor_from_class(ue.CameraActor, pos, rot)
        camera.set_actor_label("View_" + label)
        fovs = {"Terminus": 62, "SouthWestern": 74, "Portcullis": 84, "SolentSky": 57}
        if label in fovs:
            camera.get_component_by_class(ue.CameraComponent).set_field_of_view(
                fovs[label]
            )
    actors.select_nothing()
    ue.get_editor_subsystem(ue.UnrealEditorSubsystem).set_level_viewport_camera_info(
        pos, rot
    )
    if not level.save_current_level():
        raise RuntimeError("Save the level manually")
    ue.log("CityForge complete " + path)


if __name__ == "__main__" and "--check" in sys.argv:
    check(DATA, "--full" in sys.argv)
