"""Shared UE texture import and checked material wiring for the two surface passes."""

import hashlib
import json
from pathlib import Path

import cityforge_import as cf
import cityforge_street as street

import unreal as ue

lib = ue.MaterialEditingLibrary
tools = ue.AssetToolsHelpers.get_asset_tools()
props = cf.set_props
db = street.db
mp = ue.MaterialProperty
shaders = Path(__file__).parent


def verified(path, record):
    file = path / record["file"]
    if hashlib.sha256(file.read_bytes()).hexdigest() != record["sha256"]:
        raise ValueError(file)


def textures(root, out, count):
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
    if len(result) != count:
        raise ValueError("Incomplete PBR set")
    return result


class Graph:
    def __init__(self, root, role, prefix="M_F_"):
        self.mat = tools.create_asset(
            prefix + role, root + "/Materials", ue.Material, ue.MaterialFactoryNew()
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

    def custom(self, name, params, *, family="finish"):
        inputs = [props(ue.CustomInput(), input_name=k) for k in params]
        code = (shaders / (family + "_" + name + ".hlsl")).read_text(encoding="utf8")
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
