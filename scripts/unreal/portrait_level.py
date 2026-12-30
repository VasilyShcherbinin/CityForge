"""Apply the portrait layer to a fresh copy of SurveyBenchmark04 in UE."""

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
out = project.parents[1] / "runs/portrait"
src = project / "Saved/Portrait"
base = "SurveyBenchmark04"
level = next(
    x.split("=")[1]
    for x in ue.SystemLibrary.get_command_line().split()
    if x.startswith("-CFLevel=")
)
if not re.fullmatch("SurveyPortrait[A-Za-z0-9]+", level):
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
        item["role"] not in ("lamp", "pane") and not street.api.has_vertex_colors(mesh)
    ):
        raise ValueError((item["file"], item["triangles"], mesh.get_num_triangles(0)))
    return mesh


def special(role):
    g = Graph(root, role, "M_P_")
    if role == "pane":
        props(
            g.mat,
            blend_mode=ue.BlendMode.BLEND_TRANSLUCENT,
            translucency_lighting_mode=ue.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING,
            screen_space_reflections=True,
            two_sided=True,
        )
        g.output(
            mp.MP_BASE_COLOR,
            g.node(
                "Constant3Vector", constant=ue.LinearColor(0.021, 0.035, 0.045, 1.0)
            ),
        )
        fresnel = g.node("Fresnel", base_reflect_fraction=0.249, exponent=3.2)
        g.output(mp.MP_OPACITY, fresnel)
        g.scalar(mp.MP_SPECULAR, 0.72)
        g.scalar(mp.MP_ROUGHNESS, 0.075)
    elif role == "room":
        color = g.node("VertexColor")
        g.output(mp.MP_BASE_COLOR, color)
        g.output(
            mp.MP_EMISSIVE_COLOR,
            g.custom(
                "bounce",
                {"Pigment": (color, ""), "Site": (g.node("WorldPosition"), "")},
                family="portrait",
            ),
        )
        g.scalar(mp.MP_ROUGHNESS, 0.59)
    else:
        g.output(
            mp.MP_EMISSIVE_COLOR,
            g.node(
                "Constant3Vector", constant=ue.LinearColor(2250.0, 1980.0, 1570.0, 1.0)
            ),
        )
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
    volumes = [
        a
        for a in actors.values()
        if isinstance(a, ue.PostProcessVolume) and a.get_editor_property("unbound")
    ]
    if len(volumes) != 1:
        raise ValueError("Check global post process volume")
    for volume in volumes:
        volume.modify()
        settings = volume.get_editor_property("settings")
        props(
            settings,
            override_lumen_front_layer_translucency_reflections=True,
            lumen_front_layer_translucency_reflections=True,
        )
        props(volume, settings=settings)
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
                c.static_mesh.get_name() != label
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
            if role in ("lamp", "pane", "room"):
                mat = special(role)
            else:
                mat = actors["SM_CF_Centre_" + role].static_mesh_component.get_material(
                    0
                )
            a = street.actors.spawn_actor_from_object(mesh, ue.Vector())
            a.set_actor_label(label)
            c = a.static_mesh_component
            c.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
            c.set_cast_shadow(role not in ("lamp", "pane"))
        c.set_material(0, mat)
        changes[label] = info(c)
    street.actors.select_nothing()
    if not street.level.save_current_level():
        raise RuntimeError(level)
    content = project / "Content/CityForge"
    shutil.copyfile(content / base / "ground.bin", content / level / "ground.bin")
    dest = out / level
    dest.mkdir(exist_ok=True)
    (dest / "expected.json").write_text(json.dumps(changes, indent=2))
    shutil.copyfile(src / "manifest.json", dest / "manifest.json")
    ue.log("Portrait saved " + level)


build()
