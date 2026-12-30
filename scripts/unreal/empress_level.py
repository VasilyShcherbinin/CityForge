"""Build a fresh driving level for a Canute Road study, leaving Drive intact."""

import hashlib
import json
import re
import shutil

import cityforge_import as cf
import cityforge_street as street

import unreal as ue


def slate(root):
    texture = street.db.load_asset("/Game/CityForge/Southampton/Textures/T_CF_tile")
    if not texture:
        raise ValueError("Missing slate texture")
    mat = cf.material(ue, root + "/Materials", "slate", texture)
    lib = ue.MaterialEditingLibrary
    for prop, value, y in [
        (ue.MaterialProperty.MP_ROUGHNESS, 0.94, 650),
        (ue.MaterialProperty.MP_SPECULAR, 0.085, 850),
    ]:
        node = lib.create_material_expression(
            mat, ue.MaterialExpressionConstant, -300, y
        )
        cf.set_props(node, r=value)
        if not lib.connect_material_property(node, "", prop):
            raise ValueError("Slate parameter")
    lib.recompile_material(mat)
    if not street.db.save_loaded_asset(mat, False):
        raise RuntimeError("Failed to save roof material")
    return mat


arg = ue.SystemLibrary.get_command_line().split()
level = next(v.split("=")[1] for v in arg if v.startswith("-CFLevel="))
family = "Quay" if "-CFStudy=quay" in arg else "Empress"
template = "Empress03" if family == "Quay" else "Drive"
if "-CFStudy=suspects" in arg:
    family, template = "Survey", "Quay03"
if "-CFStudy=village" in arg:
    family, template = "SurveyVillage", "Survey03"
if not re.fullmatch(rf"{family}[A-Za-z0-9]*", level):
    raise ValueError(level)
root = "/Game/CityForge/" + level
if (
    street.db.does_directory_exist(root)
    or ue.EditorLoadingAndSavingUtils.get_dirty_map_packages()
):
    raise RuntimeError("Use a fresh destination and save open maps first")
src = cf.DATA.parent / "Saved"
if not street.level.new_level_from_template(
    root + "/L_" + level, f"/Game/CityForge/{template}/L_{template}"
):
    raise RuntimeError(root)
actors = {a.get_actor_label(): a for a in street.actors.get_all_level_actors()}
for folder in [family + "Base", family]:
    manifest = json.loads((src / folder / "manifest.json").read_bytes())
    for item in manifest["files"]:
        f = src / folder / item["file"]
        if hashlib.sha256(f.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f)
        mesh = cf.load_asset(ue, root + "/Meshes", item, True, f.parent)
        expected = item["triangles"]
        if "actor" in item:
            parent = actors[item["actor"]].static_mesh_component.static_mesh
            inherited = expected + item["removed"] - parent.get_num_triangles(0)
            if not 0 <= inherited <= 10:
                raise ValueError(f"Unexpected parent triangle count for {f}")
            if inherited:
                ue.log(f"{family} inherited {inherited} culled triangles on {f.name}")
            expected -= inherited
        if mesh.get_num_triangles(0) != expected or not street.api.has_vertex_colors(
            mesh
        ):
            raise ValueError(
                f"{f.name} expected {expected}, got {mesh.get_num_triangles(0)}, check colours and geometry"
            )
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
            if family == "Quay" and item["role"] == "tile":
                material = slate(root)
            if family in ("Survey", "SurveyVillage") and item["role"] == "tile":
                material = street.db.load_asset(
                    "/Game/CityForge/Quay03/Materials/M_CF_slate"
                )
        if not material:
            raise ValueError(item["role"])
        component.set_material(0, material)
street.actors.select_nothing()
if not street.level.save_current_level():
    raise RuntimeError(root)
if family == "SurveyVillage":
    maps = src.parent / "Content/CityForge"
    shutil.copyfile(maps / template / "ground.bin", maps / level / "ground.bin")
ue.log(f"{family} level saved " + level)
