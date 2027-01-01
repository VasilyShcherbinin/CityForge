"""Import an Old Town revision into a separate copy of its verified parent map."""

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
west = "-CFStudy=oldwest" in ue.SystemLibrary.get_command_line().split()
match_study = "-CFStudy=oldmatch" in ue.SystemLibrary.get_command_line().split()
core = "-CFStudy=oldcore" in ue.SystemLibrary.get_command_line().split()
study = (
    "OldMatch"
    if match_study
    else "OldCore"
    if core
    else "OldWest"
    if west
    else "OldPort"
)
if "-CFStudy=citypass" in ue.SystemLibrary.get_command_line().split():
    study = "CityPass"
out = project.parents[1] / "runs" / study.lower()
src = project / "Saved" / study
base = (
    "SurveyOldCore03"
    if match_study
    else "SurveyOldWest03"
    if core
    else "SurveyOldPort03"
    if west
    else "SurveyOldTown05"
)
if study == "CityPass":
    base = "SurveyOldMatch06"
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
    if mesh.get_num_triangles(0) != expected:
        raise ValueError((item["file"], expected, mesh.get_num_triangles(0)))
    # As in area_level, the street paving has no colour variation. Unreal
    # elides its constant white buffer when rebuilding the regraded mesh.
    white_paving = (
        item["role"] == "paving"
        and item.get("replaces") == "SM_R_Areas0_paving"
        and item.get("mean_rgb") == [1.0, 1.0, 1.0]
    )
    if (
        item["role"] not in ("lamp", "pane", "jade")
        and not white_paving
        and not street.api.has_vertex_colors(mesh)
    ):
        raise ValueError(("Missing vertex colours", item["file"]))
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
    for label, coords in read(src / "site.json")["remove"].items():
        a = actors[label]
        h = a.get_component_by_class(ue.HierarchicalInstancedStaticMeshComponent)
        a.modify()
        h.modify()
        keys = {(round(x, 3), round(y, 3)) for x, y, *_ in coords}
        remove = []
        for i in range(h.get_instance_count()):
            pos = h.get_instance_transform(i, world_space=True).translation
            if (round(pos.x / 100, 3), round(-pos.y / 100, 3)) in keys:
                remove.append(i)
        if len(remove) != len(coords):
            raise ValueError((label, len(remove), len(coords)))
        for i in reversed(remove):
            if not h.remove_instance(i):
                raise ValueError(label)
    if study == "CityPass":
        from street_planting import relocate

        relocate(actors, ue, read(src / "site.json")["planting"])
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
    if study == "CityPass":
        for label, original in read(src / "retired.json").items():
            actor = actors[label]
            if label in changes or info(actor.static_mesh_component) != original:
                raise ValueError(("Unexpected retired mesh", label))
            if not street.actors.destroy_actor(actor):
                raise RuntimeError(("Cannot retire empty batch", label))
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
    if study == "CityPass":
        shutil.copyfile(src / "retired.json", dest / "retired.json")
    for filename in ("geometry.json", "geometry.npy", "site.json"):
        shutil.copyfile(src / filename, dest / filename)
    ue.log(study + " saved " + level)


build()
