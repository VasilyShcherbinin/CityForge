"""UE 5.9 editor. Isolate the material pass from the source driving map."""

import hashlib
import json
import re
import shutil
from pathlib import Path

import cityforge_import as cf
import cityforge_street as street

import unreal as ue

lib = ue.MaterialEditingLibrary
tools = ue.AssetToolsHelpers.get_asset_tools()
props = cf.set_props
db = street.db
mp = ue.MaterialProperty
parent = "SurveyVillage03"
level = next(
    v.split("=")[1]
    for v in ue.SystemLibrary.get_command_line().split()
    if v.startswith("-CFLevel=")
)
if not re.fullmatch("SurveyFinish[A-Za-z0-9]+", level):
    raise ValueError(level)
root = "/Game/CityForge/" + level
project = cf.DATA.parent
out = project.parents[1] / "runs/finish"
folder = out / level
folder.mkdir(exist_ok=True)
sources = project / "Saved/Finish"
shaders = Path(__file__).parent


def verified(path, record):
    file = path / record["file"]
    if hashlib.sha256(file.read_bytes()).hexdigest() != record["sha256"]:
        raise ValueError(file)


def textures():
    maps = out / "maps"
    manifest = json.loads((maps / "manifest.json").read_bytes())
    result = {}
    for item in manifest["files"]:
        verified(maps, item)
        kind = item["kind"]
        tex = cf.load_asset(ue, root + "/Textures", item, folder=maps)
        mode = {"Normal": "TC_NORMALMAP", "Mask": "TC_MASKS", "Color": "TC_DEFAULT"}[
            kind
        ]
        props(
            tex,
            srgb=kind == "Color",
            compression_settings=getattr(ue.TextureCompressionSettings, mode),
        )
        if not db.save_loaded_asset(tex, False):
            raise RuntimeError(item["file"])
        result[item["role"], kind] = tex
    if len(result) != 18:
        raise ValueError("Incomplete PBR set")
    return result


class Graph:
    def __init__(self, role):
        self.mat = tools.create_asset(
            "M_F_" + role, root + "/Materials", ue.Material, ue.MaterialFactoryNew()
        )
        props(self.mat, two_sided=True)
        self.row = 0

    def node(self, kind, x=-1040, y=None, **kw):
        if y is None:
            y = self.row
            self.row += 260
        return props(
            lib.create_material_expression(
                self.mat, getattr(ue, "MaterialExpression" + kind), x, y
            ),
            **kw,
        )

    def custom(self, name, params):
        inputs = [props(ue.CustomInput(), input_name=k) for k in params]
        code = (shaders / ("finish_" + name + ".hlsl")).read_text(encoding="utf8")
        n = self.node(
            "Custom", -395, 0, description=name.title(), code=code, inputs=inputs
        )
        for key, (src, pin) in params.items():
            if not lib.connect_material_expressions(src, pin, n, key):
                raise ValueError("Custom input " + key)
        return n

    def output(self, prop, node, pin=""):
        if not lib.connect_material_property(node, pin, prop):
            raise RuntimeError(str(prop))

    def scalar(self, prop, value):
        self.output(prop, self.node("Constant", -380, r=value))

    def done(self):
        lib.recompile_material(self.mat)
        if not db.save_loaded_asset(self.mat, False):
            raise ValueError(self.mat.get_name())
        return self.mat


def glass():
    m = Graph("glass")
    params = {
        "Tint": (m.node("VertexColor"), ""),
        "Eye": (m.node("CameraVectorWS"), ""),
        "Facade": (m.node("PixelNormalWS"), ""),
        "DistanceCM": (m.node("PixelDepth"), ""),
    }
    for i, key in enumerate(("Pane", "Extent", "Variation"), 1):
        params[key] = (m.node("TextureCoordinate", coordinate_index=i), "")
    m.output(mp.MP_BASE_COLOR, m.custom("glass", params))
    m.scalar(mp.MP_SPECULAR, 0.67)
    m.scalar(mp.MP_ROUGHNESS, 0.085)
    return m.done()


def solid(role, maps):
    m = Graph(role)
    key = {"plain": "stone", "paint": "stone", "slate": "tile"}.get(role, role)

    def sample(kind, stype):
        return m.node(
            "TextureSample",
            texture=maps[key, kind],
            sampler_type=getattr(ue.MaterialSamplerType, "SAMPLERTYPE_" + stype),
        )

    mask = sample("Mask", "MASKS")
    tone = {
        "brick": (0.196, 0.173, 0.151),
        "buff": (0.267, 0.235, 0.19),
        "ashlar": (0.142, 0.128, 0.11),
    }.get(key, (0.16, 0.16, 0.16))
    params = {
        "Tint": (m.node("VertexColor"), ""),
        "Grain": (sample("Color", "COLOR"), "RGB"),
        "MaskRGB": (mask, "RGB"),
        "PositionWS": (m.node("WorldPosition"), ""),
        "Mortar": (m.node("Constant3Vector", constant=ue.LinearColor(*tone, 1.0)), ""),
        "Desaturate": (
            m.node("Constant", r=0.15 if key in ("brick", "buff") else 0.04),
            "",
        ),
    }
    m.output(mp.MP_BASE_COLOR, m.custom("wall", params))
    m.output(mp.MP_NORMAL, sample("Normal", "NORMAL"))
    if role == "paint":
        m.scalar(mp.MP_ROUGHNESS, 0.455)
    else:
        m.output(mp.MP_ROUGHNESS, mask, "G")
    m.output(mp.MP_AMBIENT_OCCLUSION, mask, "B")
    m.scalar(mp.MP_SPECULAR, 0.32 if role in ("paint", "plain") else 0.235)
    return m.done()


def build():
    if (
        db.does_directory_exist(root)
        or ue.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    ):
        raise ValueError("Use a fresh map name with clean content")
    if not street.level.new_level_from_template(
        root + "/L_" + level, "/Game/CityForge/" + parent + "/L_" + parent
    ):
        raise RuntimeError(level)
    manifest = json.loads((sources / "manifest.json").read_bytes())
    replacements = {f["actor"]: f for f in manifest["files"]}
    materials = {"glass": glass()}
    maps = textures()
    changes = {}
    for a in street.actors.get_all_level_actors():
        if not isinstance(a, ue.StaticMeshActor):
            continue
        k = a.get_actor_label()
        c = a.static_mesh_component
        if not c.static_mesh or not c.get_material(0):
            continue
        role = c.get_material(0).get_name().removeprefix("M_CF_")
        if k not in replacements and not k.startswith(
            ("CF_Marina_", "SM_CF_SurveyVillage_", "SM_CF_Quay_", "SM_CF_Union_")
        ):
            continue
        if role not in {
            "brick",
            "buff",
            "stone",
            "ashlar",
            "tile",
            "clay",
            "slate",
            "glass",
            "paint",
            "plain",
        }:
            continue
        before = c.static_mesh
        if role == "glass" and k not in replacements:
            continue
        if role not in materials:
            materials[role] = solid(role, maps)
        a.modify()
        c.modify()
        if k in replacements:
            item = replacements.pop(k)
            verified(sources, item)
            if before.get_name() != item["replaces"]:
                raise ValueError(k)
            mesh = cf.load_asset(ue, root + "/Meshes", item, True, sources)
            if (
                mesh.get_num_triangles(0) != before.get_num_triangles(0)
                or not street.api.has_vertex_colors(mesh)
                or street.api.get_num_uv_channels(mesh, 0) != 4
            ):
                raise ValueError(
                    (
                        k,
                        mesh.get_num_triangles(0),
                        before.get_num_triangles(0),
                        street.api.get_num_uv_channels(mesh, 0),
                    )
                )
            c.set_static_mesh(mesh)
        c.set_material(0, materials[role])
        changes[k] = [
            c.static_mesh.get_name(),
            materials[role].get_path_name(),
            c.static_mesh.get_num_triangles(0),
        ]
    if replacements:
        raise ValueError(replacements)
    street.actors.select_nothing()
    if not street.level.save_current_level():
        raise RuntimeError(root)
    content = project / "Content/CityForge"
    shutil.copyfile(content / parent / "ground.bin", content / level / "ground.bin")
    (folder / "expected.json").write_text(json.dumps(changes, indent=2))
    ue.log(f"Finish saved {level} {len(changes)} components {list(materials)}")


build()
