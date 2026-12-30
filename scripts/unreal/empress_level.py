"""Build a fresh driving level with the Empress Heights study, leaving Drive intact."""

import hashlib
import json
import re

import cityforge_import as cf
import cityforge_street as street

import unreal as ue

arg = ue.SystemLibrary.get_command_line().split()
level = next(v.split("=")[1] for v in arg if v.startswith("-CFLevel="))
if not re.fullmatch(r"Empress[A-Za-z0-9]*", level):
    raise ValueError(level)
root = "/Game/CityForge/" + level
if (
    street.db.does_directory_exist(root)
    or ue.EditorLoadingAndSavingUtils.get_dirty_map_packages()
):
    raise RuntimeError("Use a fresh destination and save open maps first")
src = cf.DATA.parent / "Saved"
if not street.level.new_level_from_template(
    root + "/L_" + level, "/Game/CityForge/Drive/L_Drive"
):
    raise RuntimeError(root)
actors = {a.get_actor_label(): a for a in street.actors.get_all_level_actors()}
for folder in ["EmpressBase", "Empress"]:
    manifest = json.loads((src / folder / "manifest.json").read_bytes())
    for item in manifest["files"]:
        f = src / folder / item["file"]
        if hashlib.sha256(f.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f)
        mesh = cf.load_asset(ue, root + "/Meshes", item, True, f.parent)
        if mesh.get_num_triangles(0) != item[
            "triangles"
        ] or not street.api.has_vertex_colors(mesh):
            raise ValueError(item)
        if "actor" in item:
            actor = actors[item["actor"]]
            component = actor.static_mesh_component
            if component.static_mesh.get_name() != item["replaces"]:
                raise ValueError(item["replaces"])
            material = component.get_material(0)
            actor.modify()
            component.modify()
            component.set_static_mesh(mesh)
        else:
            actor = street.actors.spawn_actor_from_object(mesh, ue.Vector())
            actor.set_actor_label(mesh.get_name())
            component = actor.static_mesh_component
            material = street.db.load_asset(
                "/Game/CityForge/Southampton/Materials/M_CF_" + item["role"]
            )
        if not material:
            raise ValueError(item["role"])
        component.set_material(0, material)
street.actors.select_nothing()
if not street.level.save_current_level():
    raise RuntimeError(root)
ue.log("Empress level saved " + level)
