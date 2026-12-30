"""Save a separate daylight and waterfront revision for SouthamptonMap."""

import json
import re
import shutil
import sys
from pathlib import Path

import cityforge_import as cf
import cityforge_street as street

import unreal as ue

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tide_sky
from surface_graph import Graph, lib, mp, props, textures, verified

project = cf.DATA.parent
out = project.parents[1] / "runs/tide"
inputs = project / "Saved/Tide"
level = next(
    s.split("=")[1]
    for s in ue.SystemLibrary.get_command_line().split()
    if s.startswith("-CFLevel=")
)
if not re.fullmatch("SurveyTide[A-Za-z0-9]+", level):
    raise ValueError(level)
base = "SurveyRealm03"
root = "/Game/CityForge/" + level


def connect(src, dst, pin="", source=""):
    if not lib.connect_material_expressions(src, source, dst, pin):
        raise ValueError(pin)


def water():
    m = Graph(root, "Estuary", "M_T_")
    props(m.mat, tangent_space_normal=False)
    position = m.node("WorldPosition", x=-1970)
    xy = m.node("ComponentMask", x=-1740, r=True, g=True, b=False, a=False)
    tile = m.node("Multiply", x=-1470, const_b=1 / 102400.0)
    centre = m.node("Add", x=-1240, const_b=0.5)
    mask = m.node(
        "TextureSample",
        texture=textures(root, out, 1)["Basin", "Mask"],
        sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_MASKS,
    )
    connect(position, xy)
    connect(xy, tile, "A")
    connect(tile, centre, "A")
    connect(centre, mask, "UVs")
    args = {"Site": (position, ""), "Harbour": (mask, "RGB")}
    m.output(mp.MP_BASE_COLOR, m.custom("water", args, family="tide"))
    args["ClockS"] = (m.node("Time"), "")
    # Reuse the original, seamless 40-mode normal map in two different
    # directions. It provides sub-wavelet breakup without more actor assets.
    normal = street.db.load_asset("/Game/CityForge/ClearDay/Textures/T_water_N")
    for label, period, u, v in [
        ("Chop", 8.7, -0.047, 0.112),
        ("Capillary", 3.15, -0.16, 0.053),
    ]:
        scale = m.node("Multiply", x=-1830, const_b=1 / (100 * period))
        pan = m.node("Panner", x=-1450, speed_x=u, speed_y=v)
        sample = m.node(
            "TextureSample",
            texture=normal,
            sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_NORMAL,
        )
        connect(xy, scale, "A")
        connect(scale, pan, "Coordinate")
        connect(pan, sample, "UVs")
        args[label] = (sample, "RGB")
    ripples = m.custom("ripples", args, family="tide")
    props(ripples, material_expression_editor_y=470)
    m.output(mp.MP_NORMAL, ripples)
    m.scalar(mp.MP_ROUGHNESS, 0.088)
    m.scalar(mp.MP_SPECULAR, 0.255)
    return m.done()


def plant(role):
    m = Graph(root, role, "M_T_")
    props(
        m.mat,
        used_with_instanced_static_meshes=True,
        used_with_nanite=role != "Herbaceous",
    )
    colors = m.node("VertexColor")
    params = {"Tint": (colors, ""), "Site": (m.node("WorldPosition"), "")}
    if role == "Bark":
        m.output(mp.MP_BASE_COLOR, m.custom("bark", params, family="tide"))
        m.scalar(mp.MP_ROUGHNESS, 0.88)
    else:
        props(m.mat, shading_model=ue.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        rand = m.node("PerInstanceRandom")
        params["Seed"] = (rand, "")
        leaf = m.custom("foliage", params, family="tide")
        m.output(mp.MP_BASE_COLOR, leaf)
        scatter = m.node("Multiply", x=-180, const_b=1.36)
        connect(leaf, scatter, "A")
        m.output(mp.MP_SUBSURFACE_COLOR, scatter)
        m.scalar(mp.MP_ROUGHNESS, 0.65)
        if role == "Herbaceous":
            wind = m.custom(
                "wind",
                {
                    "Site": params["Site"],
                    "Phase": (rand, ""),
                    "ClockS": (m.node("Time"), ""),
                    "Flex": (colors, "A"),
                },
                family="tide",
            )
            props(wind, material_expression_editor_y=590)
            m.output(mp.MP_WORLD_POSITION_OFFSET, wind)
    m.scalar(mp.MP_SPECULAR, 0.25)
    return m.done()


def atmosphere():
    for a in street.actors.get_all_level_actors():
        for kind, component in [
            (ue.DirectionalLight, ue.DirectionalLightComponent),
            (ue.SkyLight, ue.SkyLightComponent),
            (ue.SkyAtmosphere, ue.SkyAtmosphereComponent),
            (ue.VolumetricCloud, ue.VolumetricCloudComponent),
        ]:
            if not isinstance(a, kind):
                continue
            a.modify()
            c = a.get_component_by_class(component)
            c.modify()
            if kind == ue.DirectionalLight:
                c.set_intensity(46000)
                c.set_light_source_angle(0.72)
                props(
                    c,
                    use_temperature=True,
                    temperature=5800.0,
                    cast_cloud_shadows=True,
                    cloud_shadow_strength=0.29,
                )
            elif kind == ue.SkyLight:
                sky = c
                sky.set_intensity(3.65)
            elif kind == ue.SkyAtmosphere:
                c.set_mie_scattering_scale(0.011)
            elif kind == ue.VolumetricCloud:
                props(c, layer_bottom_altitude=2.25, layer_height=4.9)
    fog = street.actors.spawn_actor_from_class(
        ue.ExponentialHeightFog, ue.Vector(0, 0, 200)
    )
    fog.set_actor_label("Solent marine haze")
    c = fog.get_component_by_class(ue.ExponentialHeightFogComponent)
    props(
        c,
        fog_density=0.009,
        fog_height_falloff=0.24,
        start_distance=3400.0,
        fog_max_opacity=0.46,
    )
    sky.recapture_sky()


def build():
    if (
        street.db.does_directory_exist(root)
        or ue.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    ):
        raise RuntimeError("Choose a fresh level")
    if not street.level.new_level_from_template(
        root + "/L_" + level, "/Game/CityForge/" + base + "/L_" + base
    ):
        raise RuntimeError(root)
    folder = out / level
    folder.mkdir(exist_ok=True)
    actors = {a.get_actor_label(): a for a in street.actors.get_all_level_actors()}
    atmosphere()
    ue.log("Tide atmosphere " + str(tide_sky.state(street.actors)))
    a = actors["CF_Marina_water_00"]
    c = a.static_mesh_component
    a.modify()
    c.modify()
    c.set_material(0, water())
    meshes = {
        a.get_actor_label(): [
            c.static_mesh.get_name(),
            c.get_material(0).get_path_name(),
            c.static_mesh.get_num_triangles(0),
        ]
    }
    foliage = plant("Foliage")
    bark = plant("Bark")
    instances = {}
    for name, a in actors.items():
        if name.startswith("SM_CF_Tree") or name == "SM_R_Planter_leaves":
            a.modify()
            h = a.get_component_by_class(ue.HierarchicalInstancedStaticMeshComponent)
            h.modify()
            h.set_material(0, bark if "_bark_" in name else foliage)
            instances[name] = [
                h.get_instance_count(),
                h.static_mesh.get_name(),
                h.get_material(0).get_path_name(),
            ]
    mat = plant("Herbaceous")
    layout = json.loads((out / "layout.json").read_bytes())
    for item in json.loads((inputs / "manifest.json").read_bytes()):
        verified(inputs, item)
        label = Path(item["file"]).stem
        mesh = cf.load_asset(ue, root + "/Meshes", item, True, inputs)
        if mesh.get_num_triangles(0) != item[
            "triangles"
        ] or not street.api.has_vertex_colors(mesh):
            raise ValueError(label)
        transforms = [
            ue.Transform(
                location=ue.Vector(x * 100, -y * 100, z * 100),
                rotation=ue.Rotator(yaw=-yaw),
                scale=ue.Vector(s, s, s),
            )
            for x, y, z, yaw, _, _, s in layout[item["group"]]
        ]
        street.instances(label, mesh, mat, transforms)
        instances[label] = [len(transforms), mesh.get_name(), mat.get_path_name()]
    if len(instances) != 12:
        raise ValueError(instances)
    street.actors.select_nothing()
    if not street.level.save_current_level():
        raise RuntimeError(root)
    content = project / "Content/CityForge"
    shutil.copyfile(content / base / "ground.bin", content / level / "ground.bin")
    (folder / "expected.json").write_text(
        json.dumps(
            {
                "meshes": meshes,
                "instances": instances,
                "sky": tide_sky.state(street.actors),
            },
            indent=2,
        )
    )
    ue.log(f"Tide saved {level}")


build()
