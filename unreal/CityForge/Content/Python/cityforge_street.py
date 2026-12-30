"""Build a separate instanced street layer on the approved ClearDay map."""

import hashlib
import json
from pathlib import Path

import cityforge_import as cf

import unreal as ue

inputs = cf.DATA.parent / "Saved/StreetInputs"
assets = "/Game/CityForge/StreetAssets"
base = "/Game/CityForge/ClearDay/L_ClearDay"
lib = ue.MaterialEditingLibrary
db = ue.EditorAssetLibrary
props = cf.set_props
api = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
level = ue.get_editor_subsystem(ue.LevelEditorSubsystem)


def read_files():
    return json.loads((inputs / "street.json").read_text())


def make_material(role):
    roughness = {
        "window": 0.085,
        "body": 0.21,
        "metal": 0.29,
        "rubber": 0.76,
        "light": 0.22,
        "foliage": 0.77,
        "bark": 0.91,
        "cloth": 0.82,
        "drain": 0.58,
    }
    mat = cf.material(ue, assets + "/Materials", role, None)
    props(mat, used_with_instanced_static_meshes=True)
    if role in {"foliage", "bark"}:
        props(mat, used_with_nanite=True)
    for prop, r in [
        (ue.MaterialProperty.MP_ROUGHNESS, roughness.get(role, 0.79)),
        (
            ue.MaterialProperty.MP_METALLIC,
            {"metal": 0.83, "body": 0.24, "drain": 0.6}.get(role, 0),
        ),
    ]:
        node = lib.create_material_expression(
            mat,
            ue.MaterialExpressionConstant,
            -300,
            700 if prop == ue.MaterialProperty.MP_ROUGHNESS else 950,
        )
        props(node, r=r)
        if not lib.connect_material_property(node, "", prop):
            raise ValueError(role)
    lib.recompile_material(mat)
    db.save_loaded_asset(mat)
    return mat


def prepare():
    for role in sorted({f["role"] for f in read_files()}):
        if not db.does_asset_exist(assets + "/Materials/M_CF_" + role):
            make_material(role)
    for item in read_files():
        name = item["file"]
        if hashlib.sha256((inputs / name).read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(name)
        path = assets + "/Meshes"
        key = path + "/" + Path(name).stem
        if not db.does_asset_exist(key):
            mesh = cf.load_asset(ue, path, item, True, inputs)
        else:
            mesh = db.load_asset(key)
        if item["group"].startswith("Tree"):
            settings = api.get_nanite_settings(mesh)
            if not settings.get_editor_property("enabled"):
                props(
                    settings,
                    enabled=True,
                    shape_preservation=ue.NaniteShapePreservation.PRESERVE_AREA,
                    position_precision=5,
                )
                api.set_nanite_settings(mesh, settings)
                db.save_loaded_asset(mesh)
    ue.log("Street assets prepared")


def instances(label, mesh, mat, transforms):
    host = actors.spawn_actor_from_class(ue.Actor, ue.Vector())
    host.get_component_by_class(ue.SceneComponent).set_mobility(
        ue.ComponentMobility.STATIC
    )
    host.set_actor_label(label)
    sub = ue.get_engine_subsystem(ue.SubobjectDataSubsystem)
    parent = sub.k2_gather_subobject_data_for_instance(host)[0]
    args = ue.AddNewSubobjectParams(
        parent_handle=parent, new_class=ue.HierarchicalInstancedStaticMeshComponent
    )
    handle, reason = sub.add_new_subobject(args)
    bp = ue.SubobjectDataBlueprintFunctionLibrary
    c = bp.get_associated_object(bp.get_data(handle))
    if not c:
        raise RuntimeError(str(reason))
    c.set_mobility(ue.ComponentMobility.STATIC)
    c.set_static_mesh(mesh)
    c.set_material(0, mat)
    far = 145000 if "Tree" in label else 56000 if "Car" in label else 24000
    c.set_cull_distances(int(0.92 * far), far)
    c.add_instances(transforms, False, True, False)
    if c.get_instance_count() != len(transforms):
        raise RuntimeError(label)
    host.modify()


def place():
    layout = json.loads((inputs / "layout.json").read_text())
    transforms = {}
    for group, rows in layout.items():
        transforms[group] = [
            ue.Transform(
                location=ue.Vector(x * 100, -y * 100, z * 100),
                rotation=ue.Rotator(pitch=pitch, yaw=-yaw, roll=roll),
                scale=ue.Vector(size, size, size),
            )
            for x, y, z, yaw, pitch, roll, size in rows
        ]
    for item in read_files():
        label = Path(item["file"]).stem
        mesh = db.load_asset(assets + "/Meshes/" + label)
        mat = db.load_asset(assets + "/Materials/M_CF_" + item["role"])
        if not mesh or not mat:
            raise RuntimeError(label)
        if item["group"] == "Road":
            a = actors.spawn_actor_from_object(mesh, ue.Vector())
            a.static_mesh_component.set_material(0, mat)
            a.static_mesh_component.set_cast_shadow(item["role"] == "curb")
            a.set_actor_label(label)
        else:
            instances(label, mesh, mat, transforms[item["group"]])
    ue.log("Street instances placed")


def camera(label, eye, target, fov):
    pos = ue.Vector(*(100 * x for x in eye))
    rot = ue.MathLibrary.find_look_at_rotation(
        pos, ue.Vector(*(100 * x for x in target))
    )
    a = actors.spawn_actor_from_class(ue.CameraActor, pos, rot)
    a.set_actor_label("View_" + label)
    a.get_component_by_class(ue.CameraComponent).set_field_of_view(fov)
    return a


def build(name="StreetLife"):
    if ue.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError("Save the open level first")
    root = "/Game/CityForge/" + name
    if db.does_directory_exist(root):
        raise RuntimeError("Use a new build name")
    if not level.new_level_from_template(root + "/L_" + name, base):
        raise RuntimeError(root)
    for a in actors.get_all_level_actors():
        if isinstance(a, ue.StaticMeshActor) and "_garden_" in a.get_actor_label():
            actors.destroy_actor(a)
    place()
    camera("OceanWay", (-232, -32, 5.25), (-270, -36, 7.8), 66)
    camera("Terrace", (-445, -311, 3.74), (-424, -352, 8.0), 65)
    camera("Canute", (-318, -175, 5.15), (-240, -172, 8.0), 54)
    finish_scene(root)
    actors.select_nothing()
    if not level.save_current_level():
        raise RuntimeError(root)
    ue.log("Street saved " + name)


def finish_scene(root):
    actors.spawn_actor_from_class(ue.VolumetricCloud, ue.Vector())
    surfaces(root)


def audit(items, out, layout=None):
    if layout is None:
        layout = json.loads((inputs / "layout.json").read_text())
    by_label = {a.get_actor_label(): a for a in items}
    counts = {}
    for f in read_files():
        label = Path(f["file"]).stem
        actor = by_label[label]
        if f["group"] == "Road":
            comp = actor.static_mesh_component
        else:
            comp = actor.get_component_by_class(
                ue.HierarchicalInstancedStaticMeshComponent
            )
            if not comp or comp.get_instance_count() != len(layout[f["group"]]):
                raise RuntimeError("Missing instances " + label)
            counts[f["group"]] = comp.get_instance_count()
        if (
            comp.static_mesh.get_name() != label
            or comp.get_material(0).get_name() != "M_CF_" + f["role"]
        ):
            raise RuntimeError(label)
    (out / "instances.json").write_text(json.dumps(counts, indent=2))
    ue.log(f"Street verified {sum(counts.values())} placements")


def texture(root, name, folder=inputs):
    file = folder / (name + ".png")
    task = props(
        ue.AssetImportTask(),
        filename=str(file),
        destination_path=root + "/Textures",
        automated=True,
        save=True,
    )
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    (tex,) = task.get_objects()
    if name in {"T_AfterRain", "T_LandUse"}:
        props(
            tex, srgb=False, compression_settings=ue.TextureCompressionSettings.TC_MASKS
        )
        db.save_loaded_asset(tex)
    return tex


def finish_material(source, role, root, textures):
    """Keep district UVs and vertex tints. Sample rain across material boundaries."""
    mat = ue.AssetToolsHelpers.get_asset_tools().duplicate_asset(
        source.get_name(), root + "/Materials", source
    )

    def node(cls, x, y, **kwargs):
        return props(lib.create_material_expression(mat, cls, x, y), **kwargs)

    def wire(a, b, pin, out=""):
        if not lib.connect_material_expressions(a, out, b, pin):
            raise RuntimeError(f"{role} failed {pin}")

    def output(a, prop, out=""):
        if not lib.connect_material_property(a, out, prop):
            raise RuntimeError(role)

    def scalar(prop, value, y):
        output(node(ue.MaterialExpressionConstant, -300, y, r=value), prop)

    def multiply(input_a, input_b, y, channel=""):
        m = node(ue.MaterialExpressionMultiply, -420, y)
        wire(input_a, m, "A")
        wire(input_b, m, "B", channel)
        return m

    def surface(key, size, y):
        if role == "stone":
            return node(
                ue.MaterialExpressionTextureSample, -1080, y, texture=textures[key]
            )
        world = node(ue.MaterialExpressionWorldPosition, -1900, y)
        mask = node(
            ue.MaterialExpressionComponentMask,
            -1520,
            y,
            r=True,
            g=True,
            b=False,
            a=False,
        )
        wire(world, mask, "")
        scale = node(ue.MaterialExpressionMultiply, -1300, y, const_b=1 / size)
        wire(mask, scale, "A")
        tex = textures[key]
        sampler = (
            ue.MaterialSamplerType.SAMPLERTYPE_MASKS
            if key == "T_AfterRain"
            else ue.MaterialSamplerType.SAMPLERTYPE_COLOR
        )
        expr = node(
            ue.MaterialExpressionTextureSample,
            -1030,
            y,
            texture=tex,
            sampler_type=sampler,
        )
        wire(scale, expr, "UVs")
        return expr

    mp = ue.MaterialProperty
    color = node(ue.MaterialExpressionVertexColor, -840, -1000)
    if role in {"asphalt", "line", "yellow"}:
        rain = surface("T_AfterRain", 1340, -1600)
        output(
            multiply(color, rain, -1300, "G" if role == "asphalt" else "B"),
            mp.MP_BASE_COLOR,
        )
        output(rain, mp.MP_ROUGHNESS, "R")
    elif role in {"grass", "ground", "stone", "curb"}:
        pattern = surface(
            "T_Verge" if role == "grass" else "T_Paving",
            680 if role == "grass" else 460,
            -1500,
        )
        output(multiply(color, pattern, -1200, "RGB"), mp.MP_BASE_COLOR)
        scalar(mp.MP_ROUGHNESS, 0.63 if role != "grass" else 0.86, -590)
    elif role == "foliage":
        props(mat, shading_model=ue.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        output(color, mp.MP_SUBSURFACE_COLOR)
        scalar(mp.MP_SPECULAR, 0.24, -600)
    elif role == "glass":
        # Dark interiors let reflected buildings read at oblique angles.
        tint = node(ue.MaterialExpressionMultiply, -420, -900, const_b=0.29)
        wire(color, tint, "A")
        output(tint, mp.MP_BASE_COLOR)
        scalar(mp.MP_ROUGHNESS, 0.092, -670)
    elif role == "water":
        scalar(mp.MP_ROUGHNESS, 0.094, -730)
        tex = db.load_asset("/Game/CityForge/ClearDay/Textures/T_water_N")
        normals = []
        for y, scale, vx, vy in [
            (1400, 0.65, 0.012, 0.024),
            (1900, 1.43, -0.021, 0.012),
        ]:
            pan = node(ue.MaterialExpressionPanner, -920, y, speed_x=vx, speed_y=vy)
            uv = node(
                ue.MaterialExpressionTextureCoordinate,
                -1230,
                y,
                u_tiling=scale,
                v_tiling=scale,
            )
            wire(uv, pan, "Coordinate")
            sample = node(
                ue.MaterialExpressionTextureSample,
                -640,
                y,
                texture=tex,
                sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_NORMAL,
            )
            wire(pan, sample, "UVs")
            normals.append(sample)
        add = node(ue.MaterialExpressionAdd, -320, 1450)
        wire(normals[0], add, "A")
        wire(normals[1], add, "B")
        norm = node(ue.MaterialExpressionNormalize, -100, 1450)
        wire(add, norm, "")
        output(norm, mp.MP_NORMAL)
    lib.recompile_material(mat)
    db.save_loaded_asset(mat)
    return mat


def surfaces(root):
    textures = {k: texture(root, k) for k in ["T_AfterRain", "T_Verge", "T_Paving"]}
    variants = {}
    for a in actors.get_all_level_actors():
        if isinstance(a, ue.DirectionalLight):
            a.get_component_by_class(
                ue.DirectionalLightComponent
            ).set_light_source_angle(1.1)
        if isinstance(a, ue.PostProcessVolume):
            settings = a.get_editor_property("settings")
            props(
                settings,
                override_lumen_reflection_quality=True,
                lumen_reflection_quality=3,
                override_lumen_scene_lighting_quality=True,
                lumen_scene_lighting_quality=2,
                override_lumen_final_gather_quality=True,
                lumen_final_gather_quality=2,
            )
            props(a, settings=settings)
        c = a.get_component_by_class(ue.StaticMeshComponent)
        if not c or not c.static_mesh or not c.get_material(0):
            continue
        source = c.get_material(0)
        role = source.get_name().removeprefix("M_CF_")
        if role in {
            "asphalt",
            "line",
            "yellow",
            "grass",
            "stone",
            "ground",
            "curb",
            "foliage",
            "glass",
            "water",
        }:
            if role not in variants:
                variants[role] = finish_material(source, role, root, textures)
            c.set_material(0, variants[role])
    if len(variants) != 10:
        raise ValueError(list(variants))
