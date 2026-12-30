"""UE editor script. Derive an October afternoon from the reviewed frontage level."""

import json
import math
import re
import shutil
import sys
from pathlib import Path

import cityforge_import as cf
import cityforge_street as street

import unreal as ue

sys.path.insert(0, str(Path(__file__).resolve().parent))
import autumn_roads
import autumn_sky
from surface_graph import Graph, lib, mp, props, verified

project = cf.DATA.parent
inputs = project / "Saved/Autumn/Litter"
level = next(
    x.split("=")[1]
    for x in ue.SystemLibrary.get_command_line().split()
    if x.startswith("-CFLevel=")
)
if not re.fullmatch("SurveyAutumn[A-Za-z0-9]+", level):
    raise ValueError(level)
root = "/Game/CityForge/" + level
base = "SurveyFronts01"


def light():
    for a in street.actors.get_all_level_actors():
        if isinstance(a, ue.PostProcessVolume) and a.get_editor_property("unbound"):
            a.modify()
            s = a.get_editor_property("settings")
            for key, value in autumn_sky.POST.items():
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
                # UE Y is south. Light travels north-east from the south-west.
                a.set_actor_rotation(ue.Rotator(pitch=-26, yaw=-54, roll=0), False)
                c.set_intensity(54000)
                c.set_light_source_angle(0.86)
                props(
                    c,
                    use_temperature=True,
                    temperature=5650.0,
                    cast_cloud_shadows=True,
                    cloud_shadow_strength=0.21,
                )
            elif kind == ue.SkyLight:
                sky = c
                sky.set_intensity(3.85)
            elif kind == ue.SkyAtmosphere:
                c.set_mie_scattering_scale(0.0044)
                props(c, sky_luminance_factor=ue.LinearColor(1.0, 1.17, 1.51, 1.0))
            elif kind == ue.ExponentialHeightFog:
                props(
                    c,
                    fog_density=0.0115,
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


def canopy():
    g = Graph(root, "canopy", "M_A_")
    props(
        g.mat,
        used_with_instanced_static_meshes=True,
        used_with_nanite=True,
        shading_model=ue.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE,
    )
    leaf = g.custom(
        "canopy",
        {
            "Tint": (g.node("VertexColor"), ""),
            "Site": (g.node("WorldPosition"), ""),
            "Seed": (g.node("PerInstanceRandom"), ""),
        },
        family="autumn",
    )
    g.output(mp.MP_BASE_COLOR, leaf)
    scatter = g.node("Multiply", x=-190, const_b=1.57)
    if not lib.connect_material_expressions(leaf, "", scatter, "A"):
        raise ValueError("scattering")
    g.output(mp.MP_SUBSURFACE_COLOR, scatter)
    g.scalar(mp.MP_SPECULAR, 0.25)
    g.scalar(mp.MP_ROUGHNESS, 0.63)
    return g.done()


def trees():
    mat = canopy()
    extra = json.loads((project.parents[1] / "runs/autumn/avenue.json").read_bytes())
    changed = {}
    for a in street.actors.get_all_level_actors():
        name = a.get_actor_label()
        if not name.startswith("SM_CF_Tree"):
            continue
        a.modify()
        h = a.get_component_by_class(ue.HierarchicalInstancedStaticMeshComponent)
        h.modify()
        if "_foliage_" in name:
            h.set_material(0, mat)
        count = h.get_instance_count()
        # Keep trunks and crowns registered. Give older trees taller crowns,
        # widening only slightly to respect building and vehicle clearance.
        transforms = []
        for i in range(count):
            t = h.get_instance_transform(i, world_space=True)
            p = t.translation
            mature = 0.5 + 0.5 * math.sin(p.x * 0.0187 + p.y * 0.0103)
            scale = t.scale3d
            width = 1.015 + 0.085 * mature
            t.scale3d = ue.Vector(
                scale.x * width, scale.y * width, scale.z * (1.16 + 0.32 * mature)
            )
            transforms.append(t)
        if not h.batch_update_instances_transforms(0, transforms, True, True, True):
            raise RuntimeError(name)
        new = []
        for row in extra:
            if not name.startswith("SM_CF_Tree" + str(row["tree"]) + "_"):
                continue
            x, y, z, angle, w, height = row["pose"]
            new.append(
                ue.Transform(
                    location=ue.Vector(x * 100, -y * 100, z * 100),
                    rotation=ue.Rotator(yaw=-angle),
                    scale=ue.Vector(w, w, height),
                )
            )
        if new:
            h.add_instances(new, False, True, False)
        if h.get_instance_count() != count + len(new):
            raise ValueError(name)
        changed[name] = [
            count + len(new),
            h.static_mesh.get_name(),
            h.get_material(0).get_path_name(),
        ]
    if len(changed) != 8:
        raise ValueError(changed)
    return changed


def build():
    if (
        street.db.does_directory_exist(root)
        or ue.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    ):
        raise RuntimeError("Choose a new map name")
    if not street.level.new_level_from_template(
        root + "/L_" + level, "/Game/CityForge/" + base + "/L_" + base
    ):
        raise RuntimeError(root)
    sky = light()
    ue.log("Autumn light " + str(sky))
    instances = trees()
    ue.log("Autumn canopy ready")
    changes = autumn_roads.build(root)
    (item,) = json.loads((inputs / "manifest.json").read_bytes())
    verified(inputs, item)
    mesh = cf.load_asset(ue, root + "/Meshes", item, True, inputs)
    if mesh.get_num_triangles(0) != item[
        "triangles"
    ] or not street.api.has_vertex_colors(mesh):
        raise ValueError("Autumn ground cover")
    label = mesh.get_name()
    actor = street.actors.spawn_actor_from_object(mesh, ue.Vector())
    actor.set_actor_label(label)
    c = actor.static_mesh_component
    mat = street.db.load_asset("/Game/CityForge/SurveyFinish03/Materials/M_F_plain")
    if not mat:
        raise ValueError("Leaf material")
    c.set_material(0, mat)
    c.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
    changes[label] = [label, mat.get_path_name(), item["triangles"]]
    street.actors.select_nothing()
    if not street.level.save_current_level():
        raise RuntimeError(root)
    assets = project / "Content/CityForge"
    shutil.copyfile(
        project.parents[1] / "runs/autumn/ground.bin", assets / level / "ground.bin"
    )
    dest = project.parents[1] / "runs/autumn" / level
    dest.mkdir(exist_ok=True, parents=True)
    (dest / "expected.json").write_text(
        json.dumps({"meshes": changes, "instances": instances, "sky": sky}, indent=2)
    )
    ue.log("Autumn saved " + level)


build()
