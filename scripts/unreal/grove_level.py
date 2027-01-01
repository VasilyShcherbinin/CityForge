"""Upgrade a local subset of the tree instances in a copy of SurveyPortrait02."""

import json
import re
import shutil
import sys
from pathlib import Path

import cityforge_import as cf
import cityforge_street as street

import unreal as ue

sys.path.insert(0, str(Path(__file__).resolve().parent))
from surface_graph import Graph, lib, mp, props, verified

project = cf.DATA.parent
out = project.parents[1] / "runs/grove"
src = project / "Saved/Grove"
base = "SurveyPortrait02"
level = next(
    x.split("=")[1]
    for x in ue.SystemLibrary.get_command_line().split()
    if x.startswith("-CFLevel=")
)
if not re.fullmatch("SurveyGrove[A-Za-z0-9]+", level):
    raise ValueError(level)
root = "/Game/CityForge/" + level


def bark():
    g = Graph(root, "bark", "M_G_")
    props(g.mat, used_with_instanced_static_meshes=True, used_with_nanite=True)
    samples = []
    for channel, sampler, compression in [
        ("Color", "COLOR", "TC_DEFAULT"),
        ("Packed", "MASKS", "TC_MASKS"),
    ]:
        filename = f"T_G_Bark_{channel}.png"
        tex = cf.load_asset(
            ue, root + "/Textures", {"file": filename}, folder=src / "Textures"
        )
        props(
            tex,
            srgb=channel == "Color",
            compression_settings=getattr(ue.TextureCompressionSettings, compression),
        )
        if not street.db.save_loaded_asset(tex, False):
            raise RuntimeError(filename)
        samples.append(
            g.node(
                "TextureSample",
                texture=tex,
                sampler_type=getattr(ue.MaterialSamplerType, "SAMPLERTYPE_" + sampler),
            )
        )
    color, packed = samples
    g.output(mp.MP_BASE_COLOR, color, "RGB")
    g.output(
        mp.MP_NORMAL,
        g.custom(
            "normal",
            {"NR": (packed, "RGB"), "Strength": (g.node("Constant", r=0.75), "")},
            family="benchmark",
        ),
    )
    g.output(mp.MP_ROUGHNESS, packed, "B")
    g.scalar(mp.MP_SPECULAR, 0.32)
    return g.done()


def canopy():
    g = Graph(root, "foliage", "M_G_")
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
        family="grove",
    )
    g.output(mp.MP_BASE_COLOR, leaf)
    scatter = g.node("Multiply", x=-190, const_b=1.35)
    if not lib.connect_material_expressions(leaf, "", scatter, "A"):
        raise ValueError("scatter")
    g.output(mp.MP_SUBSURFACE_COLOR, scatter)
    g.scalar(mp.MP_SPECULAR, 0.23)
    g.scalar(mp.MP_ROUGHNESS, 0.62)
    return g.done()


def litter():
    g = Graph(root, "litter", "M_G_")
    # Let the short blades read as one continuous lawn under grazing light.
    # The back faces need the same sky-facing normal as the upper surfaces.
    props(g.mat, tangent_space_normal=False)
    up = g.node("Constant3Vector", constant=ue.LinearColor(0.0, 0.0, 1.0, 1.0))
    g.output(mp.MP_NORMAL, up)
    g.output(mp.MP_BASE_COLOR, g.node("VertexColor"))
    g.scalar(mp.MP_ROUGHNESS, 0.81)
    g.scalar(mp.MP_SPECULAR, 0.16)
    return g.done()


def transplant(actor, form, sites, park):
    h = actor.get_component_by_class(ue.HierarchicalInstancedStaticMeshComponent)
    moved = []
    actor.modify()
    h.modify()
    for i in reversed(range(h.get_instance_count())):
        t = h.get_instance_transform(i, world_space=True)
        p = t.translation
        if -1105 <= p.x / 100 <= -890 and 1090 <= -p.y / 100 <= 1560:
            if -978 < p.x / 100 < -890 and 1290 < -p.y / 100 < 1460:
                park[form % 2].append(t)
            else:
                moved.append(t)
            if not h.remove_instance(i):
                raise RuntimeError(i)
    for idx, x, y, z, yaw, s, v in sites:
        if form == idx:
            moved.append(
                ue.Transform(
                    location=ue.Vector(x * 100, -y * 100, z * 100),
                    rotation=ue.Rotator(pitch=0, yaw=-yaw, roll=0),
                    scale=ue.Vector(s, s, v),
                )
            )
    return moved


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
    actors = {a.get_actor_label(): a for a in street.actors.get_all_level_actors()}
    sites = json.loads((src / "sites.json").read_bytes())
    mats = {"bark": bark(), "foliage": canopy(), "litter": litter()}
    for name in ["plain", "paint"]:
        mats[name] = street.db.load_asset(
            "/Game/CityForge/SurveyFinish03/Materials/M_F_" + name
        )
        if not mats[name]:
            raise ValueError(name)
    changes = {}
    park = {role: [[], []] for role in ("bark", "foliage")}
    for item in json.loads((src / "manifest.json").read_bytes()):
        role = item["role"]
        mat = mats[role]
        verified(src, item)
        mesh = cf.load_asset(ue, root + "/Meshes", item, True, src)
        count = mesh.get_num_triangles(0)
        label = mesh.get_name()
        if count != item["triangles"] or (
            role in ("foliage", "litter") and not street.api.has_vertex_colors(mesh)
        ):
            raise ValueError((label, count, item["triangles"]))
        if "form" in item:
            idx = item["form"]
            if street.api.get_num_uv_channels(mesh, 0) < 1:
                raise ValueError(label)
            moved = (
                transplant(actors[f"SM_CF_Tree{idx}_{role}_0"], idx, sites, park[role])
                if idx < 4
                else park[role][idx - 4]
            )
            street.instances(label, mesh, mat, moved)
        else:
            a = street.actors.spawn_actor_from_object(mesh, ue.Vector())
            a.set_actor_label(label)
            c = a.static_mesh_component
            c.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
            c.set_cast_shadow(role != "litter")
            c.set_material(0, mat)
            changes[label] = [label, mat.get_path_name(), count]
    street.actors.select_nothing()
    if not street.level.save_current_level():
        raise RuntimeError(level)
    shutil.copyfile(
        out / "ground.bin", project / "Content/CityForge" / level / "ground.bin"
    )
    dest = out / level
    dest.mkdir(exist_ok=True)
    (dest / "expected.json").write_text(json.dumps(changes, indent=2))
    for name in ["manifest.json", "sites.json"]:
        shutil.copyfile(src / name, dest / name)
    ue.log("Grove saved " + level)


build()
