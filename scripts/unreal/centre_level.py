"""Apply the City Centre elevations to a fresh copy of SurveyAreas03 in UE."""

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
out = project.parents[1] / "runs/centre"
src = project / "Saved/Centre"
base = "SurveyAreas03"
level = next(
    x.split("=")[1]
    for x in ue.SystemLibrary.get_command_line().split()
    if x.startswith("-CFLevel=")
)
if not re.fullmatch("SurveyCentre[A-Za-z0-9]+", level):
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


def load(folder, item):
    verified(src / folder, item)
    mesh = cf.load_asset(ue, root + "/Meshes", item, True, src / folder)
    if mesh.get_num_triangles(0) != item["triangles"] or (
        not street.api.has_vertex_colors(mesh)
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
    changes = {}
    for item in read(src / "manifest.json")["files"]:
        mesh = load("", item)
        role = item["role"]
        mat = street.db.load_asset(
            "/Game/CityForge/SurveyFinish03/Materials/M_F_" + role
        )
        if not mat or (
            role == "glass" and street.api.get_num_uv_channels(mesh, 0) != 4
        ):
            raise ValueError(role)
        a = street.actors.spawn_actor_from_object(mesh, ue.Vector())
        a.set_actor_label(mesh.get_name())
        c = a.static_mesh_component
        c.set_material(0, mat)
        c.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
        changes[mesh.get_name()] = info(c)
    actors = {a.get_actor_label(): a for a in street.actors.get_all_level_actors()}
    for item in json.loads((src / "replaced.json").read_bytes()):
        verified(src, item)
        label = item["actor"]
        a = actors[label]
        c = a.static_mesh_component
        original = c.static_mesh
        mat = c.get_material(0)
        # Existing UE5.9 import dropped five faces across these three parent chunks.
        loss = {
            "CF_Outer_plain_01": 1,
            "CF_Outer_plain_02": 3,
            "CF_Outer_stone_00": 1,
        }.get(label, 0)
        if (
            original.get_name() != item["replaces"]
            or original.get_num_triangles(0)
            != item["triangles"] + item["removed"] - loss
        ):
            raise ValueError(label)
        mesh = cf.load_asset(ue, root + "/Meshes", item, True, src)
        if mesh.get_num_triangles(0) != item[
            "triangles"
        ] - loss or not street.api.has_vertex_colors(mesh):
            raise ValueError(label)
        a.modify()
        c.modify()
        if item["role"] == "glass" and street.api.get_num_uv_channels(mesh, 0) != 4:
            raise ValueError(label)
        c.set_static_mesh(mesh)
        c.set_material(0, mat)
        changes[label] = [
            mesh.get_name(),
            mat.get_path_name(),
            mesh.get_num_triangles(0),
        ]
    street.actors.select_nothing()
    if not street.level.save_current_level():
        raise RuntimeError(root)
    shutil.copyfile(
        out / "ground.bin", project / "Content/CityForge" / level / "ground.bin"
    )
    dest = out / level
    dest.mkdir(exist_ok=True)
    (dest / "expected.json").write_text(json.dumps({"meshes": changes}, indent=2))
    ue.log("Centre saved " + level)


build()
