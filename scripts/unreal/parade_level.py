"""Import the new Above Bar meshes into a separate copy of SurveyStation06."""

import json
import re
import shutil
import sys
from pathlib import Path

import cityforge_import as cf
import cityforge_street as street

import unreal as ue

sys.path.insert(0, str(Path(__file__).resolve().parent))
from surface_graph import Graph, mp, props, verified

project = cf.DATA.parent
study = "Parade"
out = project.parents[1] / "runs" / study.lower()
src = project / "Saved" / study
base = "SurveyStation06"
level = next(
    x.split("=")[1]
    for x in ue.SystemLibrary.get_command_line().split()
    if x.startswith("-CFLevel=")
)
if not re.fullmatch(rf"Survey{study}[A-Za-z0-9]+", level):
    raise ValueError(level)
root = "/Game/CityForge/" + level


def read(p):
    return json.loads(p.read_bytes())


def info(c):
    return [
        c.static_mesh.get_name(),
        c.get_material(0).get_path_name(),
        c.static_mesh.get_num_triangles(0),
    ]


def load(item):
    verified(src, item)
    mesh = cf.load_asset(ue, root + "/Meshes", item, True, src)
    # Some inherited batches already lose degenerate triangles on import.
    expected = item["triangles"]
    if "parent_count" in item:
        expected = item["parent_count"] - item["removed"]
    if mesh.get_num_triangles(0) != expected or (
        "atlas" not in item and not street.api.has_vertex_colors(mesh)
    ):
        raise ValueError((item["file"], item["triangles"], mesh.get_num_triangles(0)))
    return mesh


def parade_material(item):
    role = item["role"]
    g = Graph(root, role, "M_AB_")
    if "atlas" in item:
        verified(src, item["atlas"])
        tex = cf.load_asset(ue, root + "/Textures", item["atlas"], folder=src)
        props(tex, srgb=True, never_stream=True)
        if not street.db.save_loaded_asset(tex, False):
            raise RuntimeError(role)
        props(g.mat, blend_mode=ue.BlendMode.BLEND_MASKED, opacity_mask_clip_value=0.34)
        sample = g.node(
            "TextureSample",
            texture=tex,
            sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_COLOR,
        )
        g.output(mp.MP_BASE_COLOR, sample, "RGB")
        g.output(mp.MP_OPACITY_MASK, sample, "A")
        g.scalar(mp.MP_ROUGHNESS, 0.72)
    else:
        g.output(mp.MP_BASE_COLOR, g.node("VertexColor"))
        rough, metal = {
            "window": (0.115, 0.24),
            "metal": (0.39, 0.52),
            "enamel": (0.76, 0.0),
        }[role]
        g.scalar(mp.MP_ROUGHNESS, rough)
        g.scalar(mp.MP_METALLIC, metal)
    return g.done()


def clear_lamp(actors):
    for part in ("bark", "foliage"):
        actor = actors["SM_CF_TreeG2_" + part]
        h = actor.get_component_by_class(ue.HierarchicalInstancedStaticMeshComponent)
        remove = []
        for i in range(h.get_instance_count()):
            p = h.get_instance_transform(i, world_space=True).translation
            if abs(p.x + 100033.311) < 1 and abs(p.y + 144513.275) < 1:
                remove.append(i)
        actor.modify()
        h.modify()
        if len(remove) != 1 or not h.remove_instance(remove[0]):
            raise ValueError("Scholars Arms lamp clearance")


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
    clear_lamp(actors)
    changes = {}
    for item in read(src / "manifest.json"):
        role = item["role"]
        mesh = load(item)
        if role == "glass" and street.api.get_num_uv_channels(mesh, 0) != 4:
            raise ValueError("Lost glazing coordinates")
        if "replaces" in item:
            label = item["replaces"]
            a = actors[label]
            c = a.static_mesh_component
            if (
                c.static_mesh.get_name() != item["previous"]
                or c.static_mesh.get_num_triangles(0) != item["parent_count"]
            ):
                raise ValueError(label)
            mat = c.get_material(0)
            a.modify()
            c.modify()
            c.set_static_mesh(mesh)
        else:
            label = mesh.get_name()
            if role not in ("brick", "ashlar"):
                mat = parade_material(item)
            else:
                mat = actors["SM_CF_Centre_" + role].static_mesh_component.get_material(
                    0
                )
            a = street.actors.spawn_actor_from_object(mesh, ue.Vector())
            a.set_actor_label(label)
            c = a.static_mesh_component
            c.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
            c.set_cast_shadow("atlas" not in item)
        c.set_material(0, mat)
        changes[label] = info(c)
    street.actors.select_nothing()
    if not street.level.save_current_level():
        raise RuntimeError(level)
    content = project / "Content/CityForge"
    shutil.copyfile(
        content / base / "ground.bin",
        content / level / "ground.bin",
    )
    dest = out / level
    dest.mkdir(exist_ok=True)
    (dest / "expected.json").write_text(json.dumps(changes, indent=2))
    shutil.copyfile(src / "manifest.json", dest / "manifest.json")
    ue.log(study + " saved " + level)


build()
