"""Apply a precinct, tower or station layer to a fresh UE map."""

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
tower = "-CFStudy=tower" in ue.SystemLibrary.get_command_line().split()
station = "-CFStudy=station" in ue.SystemLibrary.get_command_line().split()
study = "Station" if station else "Tower" if tower else "Precinct"
out = project.parents[1] / "runs" / study.lower()
src = project / "Saved" / study
base = "SurveyTower02" if station else "SurveyPrecinct03" if tower else "SurveyGrove04"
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


def load(folder, item):
    verified(src / folder, item)
    mesh = cf.load_asset(ue, root + "/Meshes", item, True, src / folder)
    if mesh.get_num_triangles(0) != item["triangles"] or (
        item["role"] not in ("lamp", "pane", "sail", "jade")
        and not street.api.has_vertex_colors(mesh)
    ):
        raise ValueError((item["file"], item["triangles"], mesh.get_num_triangles(0)))
    return mesh


def jade():
    # Tinted curtain wall at John Lewis. Keep reflected colour and sky lighting.
    g = Graph(root, "jade", "M_W_")
    g.output(
        mp.MP_BASE_COLOR,
        g.node("Constant3Vector", constant=ue.LinearColor(0.026, 0.118, 0.113, 1.0)),
    )
    g.scalar(mp.MP_ROUGHNESS, 0.16)
    g.scalar(mp.MP_METALLIC, 0.17)
    g.scalar(mp.MP_SPECULAR, 0.64)
    return g.done()


def station_glass():
    # Blue-grey solar control glass on the police station end screens.
    g = Graph(root, "screen", "M_PS_")
    g.output(
        mp.MP_BASE_COLOR,
        g.node("Constant3Vector", constant=ue.LinearColor(0.074, 0.145, 0.171, 1)),
    )
    g.scalar(mp.MP_ROUGHNESS, 0.235)
    g.scalar(mp.MP_METALLIC, 0.09)
    g.scalar(mp.MP_SPECULAR, 0.49)
    return g.done()


def sail():
    # Diffuse light transmitted by the fine tensile fabric under the canopy.
    g = Graph(root, "sail", "M_W_")
    props(g.mat, shading_model=ue.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    c = g.node("Constant3Vector", constant=ue.LinearColor(0.8, 0.76, 0.625, 1.0))
    g.output(mp.MP_BASE_COLOR, c)
    g.output(
        mp.MP_SUBSURFACE_COLOR,
        g.node("Constant3Vector", constant=ue.LinearColor(0.34, 0.31, 0.24, 1.0)),
    )
    g.scalar(mp.MP_ROUGHNESS, 0.84)
    return g.done()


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
    changes = {}
    for item in read(src / "manifest.json"):
        role = item["role"]
        mesh = load("", item)
        if role == "glass" and street.api.get_num_uv_channels(mesh, 0) != 4:
            raise ValueError("Lost glazing coordinates")
        if "replaces" in item:
            label = item["replaces"]
            a = actors[label]
            c = a.static_mesh_component
            if (
                c.static_mesh.get_name() != item["previous"]
                or c.static_mesh.get_num_triangles(0)
                != item["triangles"] + item["removed"]
            ):
                raise ValueError(label)
            mat = c.get_material(0)
            a.modify()
            c.modify()
            c.set_static_mesh(mesh)
        else:
            label = mesh.get_name()
            if role == "sail":
                mat = sail()
            elif role == "jade":
                mat = station_glass() if station else jade()
            elif role in ("lamp", "pane", "room"):
                mat = actors["SM_P_" + role].static_mesh_component.get_material(0)
            else:
                mat = actors["SM_CF_Centre_" + role].static_mesh_component.get_material(
                    0
                )
            a = street.actors.spawn_actor_from_object(mesh, ue.Vector())
            a.set_actor_label(label)
            c = a.static_mesh_component
            c.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
            c.set_cast_shadow(role not in ("lamp", "pane", "sail", "jade"))
        c.set_material(0, mat)
        changes[label] = info(c)
    street.actors.select_nothing()
    if not street.level.save_current_level():
        raise RuntimeError(level)
    content = project / "Content/CityForge"
    shutil.copyfile(
        (src if tower or station else out) / "ground.bin",
        content / level / "ground.bin",
    )
    dest = out / level
    dest.mkdir(exist_ok=True)
    (dest / "expected.json").write_text(json.dumps(changes, indent=2))
    shutil.copyfile(src / "manifest.json", dest / "manifest.json")
    if not tower and not station:
        shutil.copyfile(src / "obstacles.json", dest / "obstacles.json")
    ue.log(study + " saved " + level)


build()
