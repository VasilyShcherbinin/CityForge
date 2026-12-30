"""Rebuild a fresh Ocean Village photographic review level from Tide03."""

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
fronts = "-CFStudy=fronts" in ue.SystemLibrary.get_command_line().split()
inputs = project / ("Saved/Fronts" if fronts else "Saved/Photo")
level = next(
    s.split("=")[1]
    for s in ue.SystemLibrary.get_command_line().split()
    if s.startswith("-CFLevel=")
)
if not re.fullmatch(
    ("SurveyFronts" if fronts else "SurveyPhoto") + "[A-Za-z0-9]+", level
):
    raise ValueError(level)
base = "SurveyTide03"
root = "/Game/CityForge/" + level


def build():
    if (
        street.db.does_directory_exist(root)
        or ue.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    ):
        raise RuntimeError("Choose a fresh level")
    if not street.level.new_level_from_template(
        root + "/L_" + level, "/Game/CityForge/" + base + "/L_" + base
    ):
        raise RuntimeError(root)
    folder = project.parents[1] / ("runs/fronts" if fronts else "runs/photo") / level
    folder.mkdir(exist_ok=True)
    changes = {}
    for item in json.loads((inputs / "manifest.json").read_bytes())["files"]:
        verified(inputs, item)
        label = Path(item["file"]).stem
        mesh = cf.load_asset(ue, root + "/Meshes", item, True, inputs)
        if mesh.get_num_triangles(0) != item[
            "triangles"
        ] or not street.api.has_vertex_colors(mesh):
            raise ValueError((label, item["triangles"], mesh.get_num_triangles(0)))
        role = item["role"]
        source = {
            "metal": "SurveyRealm03/Materials/M_R_metal",
            "glass": "StreetLife/Materials/M_CF_glass",
        }.get(role, "SurveyFinish03/Materials/M_F_" + role)
        mat = street.db.load_asset("/Game/CityForge/" + source)
        if not mat:
            raise ValueError(source)
        a = street.actors.spawn_actor_from_object(mesh, ue.Vector())
        a.set_actor_label(label)
        c = a.static_mesh_component
        c.set_material(0, mat)
        changes[label] = [
            mesh.get_name(),
            mat.get_path_name(),
            mesh.get_num_triangles(0),
        ]
    actors = {a.get_actor_label(): a for a in street.actors.get_all_level_actors()}
    for item in json.loads((inputs / "replaced.json").read_bytes()):
        verified(inputs, item)
        label = item["actor"]
        a = actors[label]
        c = a.static_mesh_component
        original = c.static_mesh
        mat = c.get_material(0)
        if (
            original.get_name() != item["replaces"]
            or original.get_num_triangles(0) != item["triangles"] + item["removed"]
        ):
            raise ValueError(label)
        mesh = cf.load_asset(ue, root + "/Meshes", item, True, inputs)
        if mesh.get_num_triangles(0) != item[
            "triangles"
        ] or not street.api.has_vertex_colors(mesh):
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
    # Three algorithmic placements from Realm occlude photographed frontages.
    # Verify the transform for both HISM components before touching either.
    layout = json.loads((folder.parents[1] / "realm/layout.json").read_bytes())["Tree3"]
    removals = []
    for kind in ["bark", "foliage"]:
        a = actors[f"SM_CF_Tree3_{kind}_0"]
        c = a.get_component_by_class(ue.HierarchicalInstancedStaticMeshComponent)
        indices = []
        for i in [14, 12, 0]:
            x, y, z = layout[i][:3]
            index = c.get_instance_count() - len(layout) + i
            t = c.get_instance_transform(index, world_space=True).translation
            if max(abs(t.x - 100 * x), abs(t.y + 100 * y), abs(t.z - 100 * z)) > 0.25:
                raise ValueError((i, t))
            indices.append(index)
        removals.append((a, c, indices))
    for a, c, indices in removals:
        a.modify()
        c.modify()
        for i in indices:
            if not c.remove_instance(i):
                raise ValueError(i)
    street.actors.select_nothing()
    if not street.level.save_current_level():
        raise RuntimeError(root)
    content = project / "Content/CityForge"
    shutil.copyfile(content / base / "ground.bin", content / level / "ground.bin")
    (folder / "expected.json").write_text(json.dumps(changes, indent=2))
    shutil.copyfile(inputs / "index.json", folder / "index.json")
    ue.log(f"Photo saved {level} {len(changes)} surfaces")


build()
