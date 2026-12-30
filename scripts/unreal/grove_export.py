"""Build reusable street trees and fine surface detail in Blender Python."""

import json
from pathlib import Path

import bpy
import export
import grove_floor
import grove_lawn
import grove_square
import grove_trees
import numpy as np
from photo_mirror import flat_normals
from union_castle import Geometry

OUT = Path("unreal/CityForge/Saved/Grove")


def piece(label, role, xyz, rgb, uv=None):
    xyz = np.asarray(xyz, "f")
    c = np.asarray(rgb, "f") / 255
    if not np.isfinite(xyz).all() or not ((c >= 0) & (c <= 1)).all():
        raise ValueError(label)
    rgba = np.ones((len(xyz), 3, 4), "f")
    rgba[:, :, :3] = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)[
        :, None, :
    ]
    return export.export_piece(
        OUT / f"{label}.fbx",
        xyz,
        rgba,
        role,
        surface_uv=None if uv is None else uv.astype("f"),
    )


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    OUT.mkdir(parents=True, exist_ok=True)
    new = grove_square.build()
    (OUT / "sites.json").write_text(json.dumps(new, default=float))
    m = Geometry()
    grove_floor.build(m, new)
    grove_lawn.build(m)
    files = []
    with flat_normals():
        for role, parts in m.parts.items():
            if parts:
                files.append(piece("SM_G_" + role, role, *zip(*parts, strict=True)))
        for i in range(6):
            for role, channels in grove_trees.make(i).items():
                item = piece(f"SM_CF_TreeG{i}_{role}", role, *channels)
                item["form"] = i
                files.append(item)
    (OUT / "manifest.json").write_text(json.dumps(files, indent=2))
    print([(f["file"], f["triangles"]) for f in files])


if __name__ == "__main__":
    main()
