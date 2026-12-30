"""Build a reversible Southampton land-use and frontage pass on StreetLife."""

import hashlib
import json
from pathlib import Path

import cityforge_import as cf
import cityforge_street as street

import unreal as ue

saved = street.inputs.parent
actors, db, lib, props = street.actors, street.db, street.lib, street.props


def layout():
    groups = json.loads((street.inputs / "layout.json").read_text())
    # Leave the fixed Platform Road survey position and its approach clear.
    for group, rows in groups.items():
        if group.startswith("Car"):
            groups[group] = [
                row
                for row in rows
                if (row[0] + 480.59) ** 2 + (row[1] - 200.84) ** 2 > 10**2
            ]
    groups.update(json.loads((saved / "Urban/trees.json").read_text()))
    for key, rows in json.loads((saved / "Parking/cars.json").read_text()).items():
        groups[key].extend(rows)
    return groups


def cameras():
    return {
        label: street.camera(label, eye, target, fov)
        for label, eye, target, fov in [
            ("RoyalCrescent", (-205.4, -332, 4.65), (-182, -346, 6.55), 75),
            ("GroveStreet", (-218.5, -852, 4.81), (-246, -880, 8.35), 75),
            ("CanuteRoad", (-465, -173, 4.65), (-487, -145, 7.5), 75),
            ("RailYard", (-308, -790, 156), (-200, -1130, 0), 75),
            ("UnionCastle", (-492, -196, 5.08), (-492, -150, 10.0), 57),
            ("PlatformRoad", (-480.59, -200.84, 4.70), (-488, -152, 9.05), 61),
            ("CustomHouse", (-481.25, -173.89, 5.35), (-491.6, -150, 9.12), 88),
        ]
    }


def additions():
    for folder in ("Urban", "Parking", "Frontages", "UnionBase", "Union"):
        src = saved / folder
        for item in json.loads((src / "manifest.json").read_text())["files"]:
            if (
                hashlib.sha256((src / item["file"]).read_bytes()).hexdigest()
                != item["sha256"]
            ):
                raise ValueError(item["file"])
            yield src, item


def ground_material(root, source, textures):
    # ENU mask covers E -2560..1536, N 2560..-1536. Unreal's Y already points south.
    mat = ue.AssetToolsHelpers.get_asset_tools().duplicate_asset(
        source.get_name(), root + "/Materials", source
    )
    prop = ue.MaterialProperty.MP_BASE_COLOR
    old = lib.get_material_property_input_node(mat, prop)

    def node(cls, x, y, **kw):
        return props(lib.create_material_expression(mat, cls, x, y), **kw)

    def wire(a, b, pin, out=""):
        if not lib.connect_material_expressions(a, out, b, pin):
            raise ValueError(pin)

    world = node(ue.MaterialExpressionWorldPosition, -2500, 500)
    xy = node(
        ue.MaterialExpressionComponentMask, -2220, 500, r=True, g=True, b=False, a=False
    )
    wire(world, xy, "")
    extent = node(ue.MaterialExpressionMultiply, -1920, 500, const_b=1 / 409600)
    wire(xy, extent, "A")
    offset = node(ue.MaterialExpressionAdd, -1700, 500, const_b=0.625)
    wire(extent, offset, "A")
    mask = node(
        ue.MaterialExpressionTextureSample,
        -1320,
        500,
        texture=textures["LandUse"],
        sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_MASKS,
    )
    wire(offset, mask, "UVs")
    local = node(ue.MaterialExpressionMultiply, -1740, 1040, const_b=1 / 480)
    wire(xy, local, "A")
    result = old
    for i, (key, channel) in enumerate(zip(["Flags", "Service", "Ballast"], "RGB")):
        sample = node(
            ue.MaterialExpressionTextureSample,
            -1320,
            1000 + i * 340,
            texture=textures[key],
        )
        wire(local, sample, "UVs")
        mix = node(
            ue.MaterialExpressionLinearInterpolate, -910 + i * 270, 580 + i * 360
        )
        wire(result, mix, "A")
        wire(sample, mix, "B", "RGB")
        wire(mask, mix, "Alpha", channel)
        result = mix
    if not lib.connect_material_property(result, "", prop):
        raise ValueError(source.get_name())
    lib.recompile_material(mat)
    db.save_loaded_asset(mat)
    return mat


def build(name):
    level = street.level
    if ue.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError("Save the open level first")
    root = "/Game/CityForge/" + name
    if db.does_directory_exist(root):
        raise RuntimeError("Choose a fresh level name")
    files = list(additions())
    groups = layout()
    if not level.new_level_from_template(
        root + "/L_" + name, "/Game/CityForge/StreetLife/L_StreetLife"
    ):
        raise RuntimeError(root)
    textures = {
        k: street.texture(root, "T_" + k, saved / "Urban")
        for k in ["LandUse", "Flags", "Service", "Ballast"]
    }
    mats = {}
    by_label = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
    original = {}
    for a in by_label.values():
        if isinstance(a, ue.SkyLight):
            sky = a.get_component_by_class(ue.SkyLightComponent)
            sky.set_intensity(3.35)
            sky.recapture_sky()
        if isinstance(a, ue.DirectionalLight):
            a.get_component_by_class(ue.DirectionalLightComponent).set_intensity(48500)
        if not isinstance(a, ue.StaticMeshActor):
            continue
        c = a.static_mesh_component
        mat = c.get_material(0)
        role = mat.get_name().removeprefix("M_CF_")
        original[role] = mat
        if role in {"grass", "ground"}:
            if role not in mats:
                mats[role] = ground_material(root, mat, textures)
            c.set_material(0, mats[role])
    for item in street.read_files():
        group = item["group"]
        if not group.startswith(("Tree", "Car")):
            continue
        host = by_label[Path(item["file"]).stem]
        c = host.get_component_by_class(ue.HierarchicalInstancedStaticMeshComponent)
        host.modify()
        c.modify()
        c.clear_instances()
        transforms = [
            ue.Transform(
                location=ue.Vector(x * 100, -y * 100, z * 100),
                rotation=ue.Rotator(pitch=pitch, yaw=-yaw, roll=roll),
                scale=ue.Vector(size, size, size),
            )
            for x, y, z, yaw, pitch, roll, size in groups[group]
        ]
        c.add_instances(transforms, False, True, False)
    for folder, item in files:
        role = item["role"]
        if role in original:
            mats[role] = original[role]
        elif role not in mats:
            mats[role] = cf.material(ue, root + "/Materials", role, None)
        mesh = cf.load_asset(ue, root + "/Meshes", item, True, folder)
        if "replaces" in item:
            actor = by_label[item["replaces"]]
            actor.modify()
            actor.static_mesh_component.modify()
            actor.static_mesh_component.set_static_mesh(mesh)
        else:
            actor = actors.spawn_actor_from_object(mesh, ue.Vector())
            actor.set_actor_label(mesh.get_name())
        actor.static_mesh_component.set_material(0, mats[role])
        actor.static_mesh_component.set_cast_shadow(role != "BayPaint")
    cameras()
    actors.select_nothing()
    if not level.save_current_level():
        raise RuntimeError(root)
    ue.log("Urban saved " + name)


def audit(items, out, root):
    street.audit(items, out, layout())
    by_label = {a.get_actor_label(): a for a in items}
    rows = {}
    for _, item in additions():
        key = Path(item["file"]).stem
        actor = by_label[item.get("replaces", key)]
        c = actor.static_mesh_component
        if (
            actor.get_actor_location() != ue.Vector()
            or c.static_mesh.get_name() != key
            or c.get_material(0).get_name() != "M_CF_" + item["role"]
            or not street.api.has_vertex_colors(c.static_mesh)
            or c.static_mesh.get_num_triangles(0) != item["triangles"]
        ):
            raise RuntimeError(key)
        rows[key] = [c.static_mesh.get_num_triangles(0), item["triangles"]]
    for a in items:
        if isinstance(a, ue.StaticMeshActor):
            m = a.static_mesh_component.get_material(0)
            if m.get_name() in {
                "M_CF_grass",
                "M_CF_ground",
            } and not m.get_path_name().startswith(root + "/Materials/"):
                raise RuntimeError(m.get_path_name())
    (out / "urban.json").write_text(json.dumps(rows, indent=2))
    ue.log("Urban verified " + str(rows))
