"""FBX generation for the street overlay, run under the existing bpy venv."""

import json
from pathlib import Path

import bpy
import export
import numpy as np
import realm_props


def export_assets(assets, out, *, wind=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    out.mkdir(exist_ok=True)
    prefix = "SM_T" if out.name == "Tide" else "SM_R"
    manifest = []
    for group, parts in assets.items():
        for role, (tri, rgb) in parts.items():
            if len(tri) > export.LIMIT or not np.isfinite(tri).all():
                raise ValueError(group)
            col = rgb.astype("f") / 255.0
            rgba = np.ones((len(tri), 3, 4), dtype="f")
            rgba[:, :, :3] = np.where(
                col <= 0.04045, col / 12.92, ((col + 0.055) / 1.055) ** 2.4
            )[:, None, :]
            if wind:
                # Per-vertex root weighting for the plant wind material.
                rgba[:, :, 3] = np.clip(tri[:, :, 2] / 0.85, 0, 1)
            file = out / f"{prefix}_{group}_{role}.fbx"
            # Paving samples world coordinates. Local UVs only define a
            # consistent tangent frame, including on narrow terrain cuts.
            uv = None
            if role == "paving":
                uv = (tri[:, :, :2] - tri[:, :1, :2]) * 4
            record = export.export_piece(
                file, tri.astype("f"), rgba, role, surface_uv=uv
            )
            manifest.append(dict(record, group=group))
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print(out.name, "assets", len(manifest))


def main():
    out = Path("unreal/CityForge/Saved/Realm").resolve()
    assets = realm_props.assets()
    with np.load("runs/realm/street.npz") as data:
        assets["Street"] = {r: (data[r], data[r + "_rgb"]) for r in ["cast", "paving"]}
    export_assets(assets, out)


if __name__ == "__main__":
    main()
