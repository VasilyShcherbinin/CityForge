"""Build a separate daylight level from the saved Southampton map."""
import unreal as ue

from cityforge_import import DATA, set_props

lib = ue.MaterialEditingLibrary
base = "/Game/CityForge/Southampton"


def surface(source, role, root, normal):
    tools = ue.AssetToolsHelpers.get_asset_tools()
    mat = tools.duplicate_asset(source.get_name(), root + "/Materials", source)

    def node(kind, x, y, **values):
        return set_props(lib.create_material_expression(mat, kind, x, y), **values)

    def wire(a, b, pin):
        if not lib.connect_material_expressions(a, "", b, pin):
            raise RuntimeError(pin)

    def output(expr, prop):
        if not lib.connect_material_property(expr, "", prop):
            raise RuntimeError(role)

    if role == "glass":
        tint = node(ue.MaterialExpressionVertexColor, -750, -300)
        gain = node(ue.MaterialExpressionMultiply, -400, -300, const_b=0.58)
        wire(tint, gain, "A")
        output(gain, ue.MaterialProperty.MP_BASE_COLOR)
        output(node(ue.MaterialExpressionConstant, -350, -500, r=0.14),
               ue.MaterialProperty.MP_ROUGHNESS)
    if role == "water":
        # Opaque dielectric approximation for turbid water, in linear RGB.
        color = node(ue.MaterialExpressionConstant3Vector, -400, -200,
                     constant=ue.LinearColor(0.009, 0.041, 0.049, 1))
        output(color, ue.MaterialProperty.MP_BASE_COLOR)
        output(node(ue.MaterialExpressionConstant, -400, -400, r=0.255),
               ue.MaterialProperty.MP_SPECULAR)
    if normal.exists():
        task = set_props(ue.AssetImportTask(), filename=str(normal),
                         destination_path=root + "/Textures", automated=True, save=True)
        tools.import_asset_tasks([task])
        tex, = task.get_objects()
        set_props(tex, srgb=False, compression_settings=ue.TextureCompressionSettings.TC_NORMALMAP)
        ue.EditorAssetLibrary.save_loaded_asset(tex)
        sample = node(ue.MaterialExpressionTextureSample, -350, 850, texture=tex,
                      sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        if role == "water":
            pan = node(ue.MaterialExpressionPanner, -650, 850, speed_x=0.012, speed_y=0.028)
            wire(pan, sample, "UVs")
        output(sample, ue.MaterialProperty.MP_NORMAL)
    lib.recompile_material(mat)
    ue.EditorAssetLibrary.save_loaded_asset(mat)
    return mat


def build(name="ClearDay"):
    if ue.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError("Save your current map first")
    root = "/Game/CityForge/" + name
    level = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    if ue.EditorAssetLibrary.does_directory_exist(root):
        raise ValueError("Use a fresh daylight name")
    if not level.new_level_from_template(root + "/L_" + name, base + "/L_Southampton"):
        raise RuntimeError(root)
    materials = {}
    for actor in actors.get_all_level_actors():
        if isinstance(actor, ue.DirectionalLight):
            actor.set_actor_rotation(ue.Rotator(pitch=-33, yaw=-140, roll=0), False)
            actor.get_component_by_class(ue.DirectionalLightComponent).set_intensity(55000)
        elif isinstance(actor, ue.SkyAtmosphere):
            air = actor.get_component_by_class(ue.SkyAtmosphereComponent)
            air.set_mie_scattering_scale(0.008)
        elif isinstance(actor, ue.SkyLight):
            sky = actor.get_component_by_class(ue.SkyLightComponent)
            sky.set_intensity(2.1)
            set_props(sky, real_time_capture=True)
        elif isinstance(actor, ue.StaticMeshActor):
            c = actor.static_mesh_component
            source = c.get_material(0)
            role = source.get_name().removeprefix("M_CF_")
            normal = DATA.parent / "Saved/SurfaceInputs" / f"T_{role}_N.png"
            if normal.exists() or role == "glass":
                if role not in materials:
                    materials[role] = surface(source, role, root, normal)
                c.set_material(0, materials[role])
    if len(materials) != 8:
        raise RuntimeError("Run scripts/unreal/normals.py first")
    volume = actors.spawn_actor_from_class(ue.PostProcessVolume, ue.Vector())
    settings = volume.get_editor_property("settings")
    set_props(settings, override_auto_exposure_min_brightness=True,
              override_auto_exposure_max_brightness=True,
              auto_exposure_min_brightness=12.65, auto_exposure_max_brightness=12.65,
              override_auto_exposure_bias=True, auto_exposure_bias=0,
              override_bloom_intensity=True, bloom_intensity=0.08,
              override_vignette_intensity=True, vignette_intensity=0)
    set_props(volume, unbound=True, settings=settings)
    sky.recapture_sky()
    actors.select_nothing()
    if not level.save_current_level():
        raise RuntimeError(root)
    ue.log("CF daylight complete " + name)
