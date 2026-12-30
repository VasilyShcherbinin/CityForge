"""Create a new drivable level from the verified Pass 1 level in Unreal 5.9."""

import json
import re
import shutil
import sys
from pathlib import Path

import cityforge_import as cf
import cityforge_street as street

import unreal as ue

sys.path.insert(0, str(Path(__file__).resolve().parent))
from surface_graph import Graph, lib, mp, props, textures, verified

project = cf.DATA.parent
out = project.parents[1] / "runs/realm"
inputs = project / "Saved/Realm"
level = next(
    s.split("=")[1]
    for s in ue.SystemLibrary.get_command_line().split()
    if s.startswith("-CFLevel=")
)
if not re.fullmatch("SurveyRealm[A-Za-z0-9]+", level):
    raise ValueError(level)
base = "SurveyFinish03"
root = "/Game/CityForge/" + level


def surface(role, maps):
    m = Graph(root, role, "M_R_")
    if role in ("paving", "asphalt"):
        position = m.node("WorldPosition", x=-1650)
        xy = m.node("ComponentMask", x=-1450, r=True, g=True, b=False, a=False)
        uv = m.node("Multiply", x=-1230, const_b=1 / 480.0)

        def wire(src, dst, pin):
            if not lib.connect_material_expressions(src, "", dst, pin):
                raise ValueError(pin)

        wire(position, xy, "")
        wire(xy, uv, "A")

        def sample(kind, stype):
            t = m.node(
                "TextureSample",
                texture=maps[role, kind],
                sampler_type=getattr(ue.MaterialSamplerType, "SAMPLERTYPE_" + stype),
            )
            wire(uv, t, "UVs")
            return t

        mask = sample("Mask", "MASKS")
        m.output(mp.MP_BASE_COLOR, sample("Color", "COLOR"), "RGB")
        m.output(mp.MP_NORMAL, sample("Normal", "NORMAL"))
        m.output(mp.MP_ROUGHNESS, mask, "G")
        m.output(mp.MP_AMBIENT_OCCLUSION, mask, "B")
        m.scalar(mp.MP_SPECULAR, 0.3)
    else:
        props(m.mat, used_with_instanced_static_meshes=True)
        m.output(mp.MP_BASE_COLOR, m.node("VertexColor"))
        m.scalar(
            mp.MP_ROUGHNESS,
            {"cast": 0.78, "metal": 0.39, "wood": 0.58, "leaves": 0.66}[role],
        )
        m.scalar(mp.MP_METALLIC, 0.38 if role == "metal" else 0)
    return m.done()


def instance(c):
    return [
        c.get_instance_count(),
        c.static_mesh.get_name(),
        c.get_material(0).get_path_name(),
    ]


def info(c):
    return [
        c.static_mesh.get_name(),
        c.get_material(0).get_path_name(),
        c.static_mesh.get_num_triangles(0),
    ]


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
    folder = out / level
    folder.mkdir(exist_ok=True)
    actors = {a.get_actor_label(): a for a in street.actors.get_all_level_actors()}
    layout = json.loads((out / "layout.json").read_bytes())
    transforms = {
        g: [
            ue.Transform(
                location=ue.Vector(x * 100, -y * 100, z * 100),
                rotation=ue.Rotator(pitch=pi, yaw=-yaw, roll=ro),
                scale=ue.Vector(s, s, s),
            )
            for x, y, z, yaw, pi, ro, s in poses
        ]
        for g, poses in layout.items()
    }
    changes = {}
    instances = {}
    maps = textures(root, out, 6)
    mats = {
        r: surface(r, maps)
        for r in ["metal", "cast", "leaves", "wood", "paving", "asphalt"]
    }
    for key, role in [
        ("CF_Marina_asphalt_00", "asphalt"),
        ("CF_Marina_ground_00", "paving"),
    ]:
        a = actors[key]
        a.modify()
        c = a.static_mesh_component
        c.modify()
        c.set_material(0, mats[role])
        changes[key] = info(c)
    used = set()
    for item in street.read_files():
        g = item["group"]
        if g not in transforms:
            continue
        label = Path(item["file"]).stem
        a = actors[label]
        a.modify()
        c = a.get_component_by_class(ue.HierarchicalInstancedStaticMeshComponent)
        c.modify()
        expected = c.get_instance_count() + len(layout[g])
        c.add_instances(transforms[g], False, True, False)
        if c.get_instance_count() != expected:
            raise ValueError(label)
        instances[label] = instance(c)
        used.add(g)
    for item in json.loads((inputs / "manifest.json").read_bytes()):
        verified(inputs, item)
        g = item["group"]
        label = Path(item["file"]).stem
        mesh = cf.load_asset(ue, root + "/Meshes", item, True, inputs)
        if mesh.get_num_triangles(0) != item["triangles"] or (
            item["role"] != "paving" and not street.api.has_vertex_colors(mesh)
        ):
            raise ValueError((label, item["triangles"], mesh.get_num_triangles(0)))
        mat = mats[item["role"]]
        if g == "Street":
            a = street.actors.spawn_actor_from_object(mesh, ue.Vector())
            a.set_actor_label(label)
            c = a.static_mesh_component
            c.set_cast_shadow(False)
            c.set_material(0, mat)
            changes[label] = info(c)
        else:
            street.instances(label, mesh, mat, transforms[g])
            instances[label] = [len(layout[g]), mesh.get_name(), mat.get_path_name()]
            used.add(g)
    if set(layout) != used:
        raise ValueError(set(layout) - used)
    street.actors.select_nothing()
    if not street.level.save_current_level():
        raise RuntimeError(root)
    shutil.copyfile(
        out / "ground.bin", project / "Content/CityForge" / level / "ground.bin"
    )
    (folder / "expected.json").write_text(
        json.dumps({"meshes": changes, "instances": instances}, indent=2)
    )
    ue.log(
        f"Realm saved {level} {len(changes)} surfaces {len(instances)} instance components"
    )


build()
