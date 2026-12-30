"""Apply the district layers to a fresh copy of SurveyAutumn03 in UE."""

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
out = project.parents[1] / "runs/areas"
src = project / "Saved/Areas"
base = "SurveyAutumn03"
level = next(
    x.split("=")[1]
    for x in ue.SystemLibrary.get_command_line().split()
    if x.startswith("-CFLevel=")
)
if not re.fullmatch("SurveyAreas[A-Za-z0-9]+", level):
    raise ValueError(level)
root = "/Game/CityForge/" + level


def read(p):
    return json.loads(p.read_bytes())


def material(role):
    if role in ("paving", "cast"):
        prefix = "SurveyRealm03/Materials/M_R_"
    else:
        prefix = "SurveyFinish03/Materials/M_F_"
    mat = street.db.load_asset("/Game/CityForge/" + prefix + role)
    if not mat:
        raise ValueError(role)
    return mat


def info(c):
    return [
        c.static_mesh.get_name(),
        c.get_material(0).get_path_name(),
        c.static_mesh.get_num_triangles(0),
    ]


def load(folder, item):
    verified(src / folder, item)
    mesh = cf.load_asset(ue, root + "/Meshes", item, True, src / folder)
    # UE discards constant white vertex colours on the world-space paving.
    if mesh.get_num_triangles(0) != item["triangles"] or (
        item["role"] != "paving" and not street.api.has_vertex_colors(mesh)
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
    windows = {v["actor"]: v for v in read(src / "Windows/manifest.json")["files"]}
    changes = {}
    for name, a in actors.items():
        if not name.startswith(("CF_Outer_", "SM_CF_Survey_", "SM_CF_Empress_")):
            continue
        if not isinstance(a, ue.StaticMeshActor):
            continue
        c = a.static_mesh_component
        role = c.get_material(0).get_name().removeprefix("M_CF_")
        if role == "ground":
            role = "paving"
        if role not in {
            "brick",
            "ashlar",
            "glass",
            "plain",
            "paint",
            "tile",
            "clay",
            "buff",
            "stone",
            "paving",
        }:
            continue
        a.modify()
        c.modify()
        if role == "glass":
            item = windows.pop(name)
            if item["replaces"] != c.static_mesh.get_name():
                raise ValueError(name)
            mesh = load("Windows", item)
            if street.api.get_num_uv_channels(mesh, 0) != 4 or mesh.get_num_triangles(
                0
            ) != c.static_mesh.get_num_triangles(0):
                raise ValueError(name)
            c.set_static_mesh(mesh)
        c.set_material(0, material(role))
        changes[name] = info(c)
    if windows:
        raise ValueError(windows)
    ue.log("Areas surfaces " + str(len(changes)))
    for item in read(src / "Street/manifest.json"):
        mesh = load("Street", item)
        name = mesh.get_name()
        a = street.actors.spawn_actor_from_object(mesh, ue.Vector())
        a.set_actor_label(name)
        c = a.static_mesh_component
        c.set_material(0, material(item["role"]))
        c.set_cast_shadow(False)
        c.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
        changes[name] = info(c)
    instances = {}
    layout = read(out / "layout.json") | read(out / "plants.json")
    for group, poses in layout.items():
        transforms = []
        for x, y, z, yaw, pitch, roll, s, *vertical in poses:
            transforms.append(
                ue.Transform(
                    location=ue.Vector(x * 100, -y * 100, z * 100),
                    rotation=ue.Rotator(pitch=pitch, yaw=-yaw, roll=roll),
                    scale=ue.Vector(s, s, vertical[0] if vertical else s),
                )
            )
        prefix = (
            (
                "SM_CF_"
                if group.startswith(("Tree", "Person"))
                else "SM_T_"
                if group in {"Border", "Shrub", "Tussock"}
                else "SM_R_"
            )
            + group
            + "_"
        )
        selected = [n for n in actors if n.startswith(prefix)]
        if not selected:
            raise ValueError(group)
        for n in selected:
            a = actors[n]
            c = a.get_component_by_class(ue.HierarchicalInstancedStaticMeshComponent)
            a.modify()
            c.modify()
            expected = c.get_instance_count() + len(poses)
            c.add_instances(transforms, False, True, False)
            if expected != c.get_instance_count():
                raise RuntimeError(n)
            instances[n] = [
                expected,
                c.static_mesh.get_name(),
                c.get_material(0).get_path_name(),
            ]
    street.actors.select_nothing()
    if not street.level.save_current_level():
        raise RuntimeError(root)
    shutil.copyfile(
        out / "ground.bin", project / "Content/CityForge" / level / "ground.bin"
    )
    dest = out / level
    dest.mkdir(exist_ok=True)
    (dest / "expected.json").write_text(
        json.dumps({"meshes": changes, "instances": instances}, indent=2)
    )
    ue.log("Areas saved " + level)


build()
