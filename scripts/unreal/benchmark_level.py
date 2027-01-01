"""UE editor script. Benchmark a copy of the reviewed city centre map."""

import json
import re
import shutil
import sys
from pathlib import Path

import cityforge_import as cf
import cityforge_street as street

import unreal as ue

sys.path.insert(0, str(Path(__file__).resolve().parent))
import autumn_sky
from surface_graph import Graph, lib, mp, props, verified

project = cf.DATA.parent
inputs = project / "Saved/Benchmark"
level = next(
    x.split("=")[1]
    for x in ue.SystemLibrary.get_command_line().split()
    if x.startswith("-CFLevel=")
)
if not re.fullmatch("SurveyBenchmark[A-Za-z0-9]+", level):
    raise ValueError(level)
root = "/Game/CityForge/" + level
base = "SurveyCentre10"


def light():
    for a in street.actors.get_all_level_actors():
        if isinstance(a, ue.PostProcessVolume) and a.get_editor_property("unbound"):
            a.modify()
            s = a.get_editor_property("settings")
            for key, value in (
                autumn_sky.POST
                | {
                    "color_contrast": (1.0, 1.0, 1.0, 0.99),
                    "color_saturation_shadows": (1.0, 1.0, 1.0, 0.83),
                    "motion_blur_amount": 0.04,
                }
            ).items():
                s.set_editor_property("override_" + key, True)
                s.set_editor_property(
                    key, ue.Vector4(*value) if isinstance(value, tuple) else value
                )
            props(a, settings=s)
        for kind, component in [
            (ue.DirectionalLight, ue.DirectionalLightComponent),
            (ue.SkyLight, ue.SkyLightComponent),
            (ue.SkyAtmosphere, ue.SkyAtmosphereComponent),
            (ue.ExponentialHeightFog, ue.ExponentialHeightFogComponent),
            (ue.VolumetricCloud, ue.VolumetricCloudComponent),
        ]:
            if not isinstance(a, kind):
                continue
            a.modify()
            c = a.get_component_by_class(component)
            c.modify()
            if kind == ue.DirectionalLight:
                # UE Y is south. Light travels north-west from the south-east.
                a.set_actor_rotation(ue.Rotator(pitch=-30, yaw=-121, roll=0), False)
                c.set_intensity(49800)
                c.set_light_source_angle(0.63)
                props(
                    c,
                    use_temperature=True,
                    temperature=5650.0,
                    cast_cloud_shadows=True,
                    cloud_shadow_strength=0.21,
                    contact_shadow_length=0.085,
                )
            elif kind == ue.SkyLight:
                sky = c
                sky.set_intensity(4.58)
            elif kind == ue.SkyAtmosphere:
                c.set_mie_scattering_scale(0.0044)
                props(c, sky_luminance_factor=ue.LinearColor(1.0, 1.12, 1.32, 1.0))
            elif kind == ue.ExponentialHeightFog:
                props(
                    c,
                    fog_density=0.014,
                    fog_height_falloff=0.21,
                    start_distance=2100.0,
                    fog_max_opacity=0.55,
                )
            elif kind == ue.VolumetricCloud:
                props(c, layer_bottom_altitude=1.64, layer_height=5.05)
    sky.recapture_sky()
    result = autumn_sky.state(street.actors)
    if "grade" not in result or "sun" not in result:
        raise ValueError(result)
    return result


def glass():
    m = Graph(root, "glass", "M_B_")
    params = {
        "Tint": (m.node("VertexColor"), ""),
        "Eye": (m.node("CameraVectorWS"), ""),
        "Facade": (m.node("PixelNormalWS"), ""),
        "DistanceCM": (m.node("PixelDepth"), ""),
    }
    for i, key in enumerate(("Pane", "Extent", "Variation"), 1):
        params[key] = (m.node("TextureCoordinate", coordinate_index=i), "")
    base_color = m.custom("glass", params)
    m.output(mp.MP_BASE_COLOR, base_color)
    params["Site"] = (m.node("WorldPosition"), "")
    params["Base"] = (base_color, "")
    m.output(mp.MP_EMISSIVE_COLOR, m.custom("interior", params, family="benchmark"))
    m.scalar(mp.MP_SPECULAR, 0.67)
    m.scalar(mp.MP_ROUGHNESS, 0.085)
    return m.done()


out = project.parents[1] / "runs/benchmark"
look_only = "-CFLookOnly" in ue.SystemLibrary.get_command_line().split()


def scans():
    result = {}
    for kind, (name, period, mean, strength) in enumerate(
        [
            ("Brick", 3.0, (0.415, 0.176, 0.087), 0.82),
            ("Stone", 2.0, (0.694, 0.456, 0.268), 3.1),
            ("Paving", 1.8, (0.218, 0.177, 0.134), 1.14),
        ]
    ):
        m = Graph(root, name.lower(), "M_B_")
        site = m.node("WorldPosition")
        projected = m.custom(
            "project",
            {
                "Site": (site, ""),
                "Period": (m.node("Constant", r=period), ""),
                "Ground": (m.node("Constant", r=float(kind == 2)), ""),
            },
            family="benchmark",
        )
        uv = m.node("ComponentMask", r=True, g=True, b=False, a=False)

        def wire(src, dst, pin, output=""):
            if not lib.connect_material_expressions(src, output, dst, pin):
                raise ValueError(pin)

        wire(projected, uv, "")
        samples = []
        for channel, sampler, compression in [
            ("Color", "COLOR", "TC_DEFAULT"),
            ("Packed", "MASKS", "TC_MASKS"),
        ]:
            filename = f"T_B_{name}_{channel}.png"
            tex = cf.load_asset(
                ue, root + "/Textures", {"file": filename}, folder=inputs / "Textures"
            )
            props(
                tex,
                srgb=channel == "Color",
                compression_settings=getattr(
                    ue.TextureCompressionSettings, compression
                ),
            )
            if not street.db.save_loaded_asset(tex, False):
                raise RuntimeError(filename)
            sample = m.node(
                "TextureSample",
                texture=tex,
                sampler_type=getattr(ue.MaterialSamplerType, "SAMPLERTYPE_" + sampler),
            )
            wire(uv, sample, "UVs")
            samples.append(sample)
        color, packed = samples
        basecolor = m.custom(
            "surface",
            {
                "Site": (site, ""),
                "Tint": (m.node("VertexColor"), ""),
                "Grain": (color, "RGB"),
                "Mean": (
                    m.node("Constant3Vector", constant=ue.LinearColor(*mean, 1.0)),
                    "",
                ),
                "Kind": (m.node("Constant", r=float(kind)), ""),
            },
            family="benchmark",
        )
        m.output(mp.MP_BASE_COLOR, basecolor)
        normal = m.custom(
            "normal",
            {"NR": (packed, "RGB"), "Strength": (m.node("Constant", r=strength), "")},
            family="benchmark",
        )
        m.output(mp.MP_NORMAL, normal)
        rough = m.node("Multiply", const_b=(0.84, 0.57, 0.79)[kind])
        wire(packed, rough, "A", "B")
        adjusted = m.node("Add", const_b=(0.065, 0.455, 0.04)[kind])
        wire(rough, adjusted, "A")
        m.output(mp.MP_ROUGHNESS, adjusted)
        m.scalar(mp.MP_SPECULAR, 0.34)
        mat = m.done()
        for key in (("M_F_brick", "M_F_buff"), ("M_F_ashlar",), ("M_R_paving",))[kind]:
            result[key] = mat
    return result


def canopy():
    g = Graph(root, "canopy", "M_B_")
    props(
        g.mat,
        used_with_instanced_static_meshes=True,
        used_with_nanite=True,
        shading_model=ue.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE,
    )
    leaf = g.custom(
        "canopy",
        {
            "LeafUV": (g.node("TextureCoordinate", coordinate_index=0), ""),
            "Tint": (g.node("VertexColor"), ""),
            "Site": (g.node("WorldPosition"), ""),
            "Seed": (g.node("PerInstanceRandom"), ""),
        },
        family="benchmark",
    )
    g.output(mp.MP_BASE_COLOR, leaf)
    scatter = g.node("Multiply", x=-190, const_b=1.57)
    if not lib.connect_material_expressions(leaf, "", scatter, "A"):
        raise ValueError("scattering")
    g.output(mp.MP_SUBSURFACE_COLOR, scatter)
    g.scalar(mp.MP_SPECULAR, 0.25)
    g.scalar(mp.MP_ROUGHNESS, 0.63)
    return g.done()


def add_street(changes, instances):
    actors = {a.get_actor_label(): a for a in street.actors.get_all_level_actors()}
    leaves = canopy()
    for item in json.loads((inputs / "manifest.json").read_bytes())["files"]:
        verified(inputs, item)
        mesh = cf.load_asset(ue, root + "/Meshes", item, True, inputs)
        if mesh.get_num_triangles(0) != item[
            "triangles"
        ] or not street.api.has_vertex_colors(mesh):
            raise ValueError(
                (item["file"], item["triangles"], mesh.get_num_triangles(0))
            )
        if item["role"] in ("foliage", "cloth"):
            form = mesh.get_name().split("_")[-1]
            label = f"SM_CF_{form}_{item['role']}_0"
            a = actors[label]
            a.modify()
            h = a.get_component_by_class(ue.HierarchicalInstancedStaticMeshComponent)
            h.modify()
            surface = leaves if item["role"] == "foliage" else h.get_material(0)
            h.set_static_mesh(mesh)
            h.set_material(0, surface)
            instances[label] = [
                h.get_instance_count(),
                mesh.get_name(),
                surface.get_path_name(),
            ]
            continue
        mat = street.db.load_asset(
            "/Game/CityForge/SurveyAutumn03/Materials/M_A_roadpaint"
            if item["role"] == "roadpaint"
            else "/Game/CityForge/SurveyFinish03/Materials/M_F_" + item["role"]
        )
        if not mat:
            raise ValueError(item["role"])
        name = mesh.get_name()
        a = street.actors.spawn_actor_from_object(mesh, ue.Vector())
        a.set_actor_label(name)
        c = a.static_mesh_component
        c.set_material(0, mat)
        c.set_cast_shadow(item["role"] != "roadpaint")
        c.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
        changes[name] = info(c)


def info(c):
    return [
        c.static_mesh.get_name(),
        c.get_material(0).get_path_name(),
        c.static_mesh.get_num_triangles(0),
    ]


def build():
    if (
        street.db.does_directory_exist(root)
        or ue.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    ):
        raise RuntimeError("Fresh map required")
    if not street.level.new_level_from_template(
        root + "/L_" + level, "/Game/CityForge/" + base + "/L_" + base
    ):
        raise RuntimeError(root)
    sky = light()
    mats = {"M_F_glass": glass()}
    if not look_only:
        mats.update(scans())
    changes = {}
    instances = {}
    for a in street.actors.get_all_level_actors():
        if not isinstance(a, ue.StaticMeshActor):
            continue
        c = a.static_mesh_component
        if not c.static_mesh or not c.get_material(0):
            continue
        name = c.get_material(0).get_name()
        if name in mats:
            a.modify()
            c.modify()
            c.set_material(0, mats[name])
            changes[a.get_actor_label()] = info(c)
    content = project / "Content/CityForge"
    ground = content / base / "ground.bin"
    if not look_only:
        add_street(changes, instances)
        ground = out / "ground.bin"
    street.actors.select_nothing()
    if not street.level.save_current_level():
        raise RuntimeError(root)
    shutil.copyfile(ground, content / level / "ground.bin")
    dest = out / level
    dest.mkdir(exist_ok=True)
    (dest / "expected.json").write_text(
        json.dumps({"meshes": changes, "sky": sky, "instances": instances}, indent=2)
    )
    ue.log("Benchmark saved " + level)


build()
