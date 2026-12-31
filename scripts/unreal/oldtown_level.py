"""Import the new Old Town meshes into a separate copy of SurveyParade01."""

import json
import re
import shutil
import sys
from pathlib import Path

import cityforge_import as cf
import cityforge_street as street

import unreal as ue

sys.path.insert(0, str(Path(__file__).resolve().parent))
from surface_graph import verified

project = cf.DATA.parent
study = "OldTown"
out = project.parents[1] / "runs" / study.lower()
src = project / "Saved" / study
base = "SurveyParade01"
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
        item["role"] not in ("lamp", "pane", "jade")
        and not street.api.has_vertex_colors(mesh)
    ):
        raise ValueError((item["file"], item["triangles"], mesh.get_num_triangles(0)))
    return mesh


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
    x, y, z = read(src / "square.json")["tree"]
    for part in ("bark", "foliage"):
        a = actors["SM_CF_TreeG2_" + part]
        h = a.get_component_by_class(ue.HierarchicalInstancedStaticMeshComponent)
        a.modify()
        h.modify()
        h.add_instances(
            [
                ue.Transform(
                    location=ue.Vector(x * 100, -y * 100, z * 100),
                    rotation=ue.Rotator(yaw=32),
                    scale=ue.Vector(1.07, 1.07, 1.26),
                )
            ],
            False,
            True,
            False,
        )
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
            if role in ("lamp", "pane", "room"):
                template = "SM_P_" + role
            elif role == "jade":
                template = "SM_W_jade"
            else:
                template = "SM_CF_Centre_" + role
            mat = actors[template].static_mesh_component.get_material(0)
            a = street.actors.spawn_actor_from_object(mesh, ue.Vector())
            a.set_actor_label(label)
            c = a.static_mesh_component
            c.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
            c.set_cast_shadow(role not in ("lamp", "pane", "jade"))
        c.set_material(0, mat)
        changes[label] = info(c)
    street.actors.select_nothing()
    if not street.level.save_current_level():
        raise RuntimeError(level)
    content = project / "Content/CityForge"
    shutil.copyfile(
        src / "ground.bin",
        content / level / "ground.bin",
    )
    dest = out / level
    dest.mkdir(exist_ok=True)
    (dest / "expected.json").write_text(json.dumps(changes, indent=2))
    shutil.copyfile(src / "manifest.json", dest / "manifest.json")
    for filename in ("geometry.json", "geometry.npy", "square.json"):
        shutil.copyfile(src / filename, dest / filename)
    ue.log(study + " saved " + level)


build()
