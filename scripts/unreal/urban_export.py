"""Export terrain-following boundaries using the v2 FBX convention."""

import json
from pathlib import Path

import bpy
import numpy as np
from export import LIMIT, export_piece


def main():
    root = Path("unreal/CityForge/Saved/Urban").resolve()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    items = []
    for role in ("Boundary", "Relief"):
        data = np.load(root / (role.lower() + ".npz"))
        tri = data["tri"]
        rgb = data["colors"] / 255
        rgb = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
        for i in range(0, len(tri), LIMIT):
            xyz = tri[i : i + LIMIT]
            rgba = np.ones((len(xyz), 3, 4), dtype="f")
            rgba[:, :, :3] = rgb[i : i + LIMIT, None, :]
            items.append(
                export_piece(root / f"SM_CF_{role}_{i // LIMIT}.fbx", xyz, rgba, role)
            )
    (root / "manifest.json").write_text(json.dumps({"files": items}, indent=2))


if __name__ == "__main__":
    main()
